# The HR assistant's Azure resources as code (M8.07). The same parts deploy/azure/deploy.sh makes by hand.
# READ IT, DON'T APPLY IT in class: `terraform plan` (or `tofu plan`) only, against a lab subscription (VERIFY).
# Terraform 1.6+ is BSL 1.1 (source available, IBM); OpenTofu (Linux Foundation, MPL 2.0) runs the same file.

terraform {
  required_version = ">= 1.6"
  required_providers {
    azurerm = {
      source  = "hashicorp/azurerm"
      version = "~> 4.0" # VERIFY the current major version before use
    }
  }
  # State holds resource ids AND secret values: keep it in a locked, private storage account, never in Git.
  backend "azurerm" {
    resource_group_name  = "tfstate-rg"
    storage_account_name = "tfstatenilaveli"
    container_name       = "tfstate"
    key                  = "hr-assistant.tfstate"
  }
}

provider "azurerm" {
  features {}
}

resource "azurerm_resource_group" "hr" {
  name     = "hr-${var.env}"
  location = var.location
}

resource "azurerm_log_analytics_workspace" "hr" {
  name                = "hr-logs-${var.env}"
  resource_group_name = azurerm_resource_group.hr.name
  location            = azurerm_resource_group.hr.location
  sku                 = "PerGB2018"
  retention_in_days   = 30
}

resource "azurerm_container_registry" "hr" {
  name                = "hrassistant${var.env}acr"
  resource_group_name = azurerm_resource_group.hr.name
  location            = azurerm_resource_group.hr.location
  sku                 = "Basic"
  admin_enabled       = false # the app pulls with its own identity, not a password
}

resource "azurerm_container_app_environment" "hr" {
  name                       = "hr-env-${var.env}"
  resource_group_name        = azurerm_resource_group.hr.name
  location                   = azurerm_resource_group.hr.location
  log_analytics_workspace_id = azurerm_log_analytics_workspace.hr.id
}

resource "azurerm_container_app" "assistant" {
  name                         = "hr-assistant"
  resource_group_name          = azurerm_resource_group.hr.name
  container_app_environment_id = azurerm_container_app_environment.hr.id
  revision_mode                = "Single"

  identity {
    type = "SystemAssigned"
  }

  secret {
    name  = "model-key"
    value = var.model_api_key # comes from a variable at plan time, never written in this file
  }

  template {
    min_replicas = 0
    max_replicas = 2
    container {
      name   = "app"
      image  = "${azurerm_container_registry.hr.login_server}/hr-assistant:${var.image_tag}"
      cpu    = 0.5
      memory = "1Gi"
      env {
        name  = "APP_ENV"
        value = "prod"
      }
      env {
        name        = "MODEL_API_KEY"
        secret_name = "model-key"
      }
    }
  }

  ingress {
    external_enabled = true
    target_port      = 8000
    traffic_weight {
      latest_revision = true
      percentage      = 100
    }
  }
}
