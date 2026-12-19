variable "env" {
  type    = string
  default = "dev"
}

variable "location" {
  type    = string
  default = "centralindia"
}

variable "image_tag" {
  type        = string
  description = "A version tag such as v3, never latest"
}

variable "model_api_key" {
  type      = string
  sensitive = true # hidden in plan output, but still stored in the state file
}
