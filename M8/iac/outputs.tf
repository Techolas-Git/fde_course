output "app_url" {
  value = "https://${azurerm_container_app.assistant.ingress[0].fqdn}"
}
