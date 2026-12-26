terraform {
  required_providers {
    virtualbox = {
      source  = "shekeriev/virtualbox"
      version = "0.0.4"
    }

    local = {
      source  = "hashicorp/local"
      version = "~> 2.5"
    }
  }
}

provider "virtualbox" {
  delay      = 100
  mintimeout = 40
}

# Пути к образам виртуальных машин
variable "ubuntu_image" {
  description = "Path to Ubuntu 24.04 box image"
  type        = string
  default     = "../../../terraform-images/Ubuntu 24.04.box"
}

variable "centos_image" {
  description = "Path to CentOS 7 box image"
  type        = string
  default     = "../../../terraform-images/CentOS7.box"
}

# Название сетевого адаптера VirtualBox
variable "host_interface" {
  description = "VirtualBox host-only network adapter"
  type        = string
  default     = "VirtualBox Host-Only Ethernet Adapter"
}

# Используем одно ядро для стабильной работы VirtualBox
# при включённом Hyper-V на хостовой системе
resource "virtualbox_vm" "ubuntu" {
  name   = "wiki-ubuntu"
  image  = var.ubuntu_image
  cpus   = 1
  memory = "2.0 gib"

  network_adapter {
    type   = "nat"
    device = "IntelPro1000MTDesktop"
  }

  network_adapter {
    type           = "hostonly"
    device         = "IntelPro1000MTDesktop"
    host_interface = var.host_interface
  }
}

resource "virtualbox_vm" "centos" {
  name   = "wiki-centos"
  image  = var.centos_image
  cpus   = 2
  memory = "2.0 gib"

  network_adapter {
    type   = "nat"
    device = "IntelPro1000MTDesktop"
  }

  network_adapter {
    type           = "hostonly"
    device         = "IntelPro1000MTDesktop"
    host_interface = var.host_interface
  }
}

# IP-адреса виртуальных машин
output "ubuntu_ip" {
  value = virtualbox_vm.ubuntu.network_adapter[1].ipv4_address
}

output "centos_ip" {
  value = virtualbox_vm.centos.network_adapter[1].ipv4_address
}

# Автоматическая генерация inventory для Ansible
resource "local_file" "inventory" {
  filename = "${path.module}/../ansible/inventory.ini"

  content = <<-EOT
    [ubuntu]
    wiki-ubuntu ansible_host=${virtualbox_vm.ubuntu.network_adapter[1].ipv4_address}

    [centos]
    wiki-centos ansible_host=${virtualbox_vm.centos.network_adapter[1].ipv4_address}

    [all:vars]
    ansible_user=vagrant
    ansible_connection=ssh
  EOT
}