$ErrorActionPreference = "Stop"

Set-Location $PSScriptRoot

$env:Path += ";C:\Program Files\Oracle\VirtualBox"

$networkScript = Join-Path $PSScriptRoot "configure-ubuntu-network.sh"

if (-not (Test-Path $networkScript)) {
    throw "Network configuration script not found"
}

$networkJob = Start-Job -ArgumentList $networkScript -ScriptBlock {
    param($networkScript)

    $env:Path += ";C:\Program Files\Oracle\VirtualBox"

    for ($i = 0; $i -lt 120; $i++) {
        VBoxManage guestcontrol wiki-ubuntu run `
            --exe /usr/bin/id `
            --username vagrant `
            --password vagrant `
            --timeout 5000 `
            --wait-stdout 2>$null

        if ($LASTEXITCODE -eq 0) {
            # Копируем скрипт внутрь виртуальной машины без использования SSH
            VBoxManage guestcontrol wiki-ubuntu copyto `
                --username vagrant `
                --password vagrant `
                --target-directory /tmp/ `
                $networkScript

            if ($LASTEXITCODE -eq 0) {
                # Запускаем настройку host-only адаптера с правами root
                VBoxManage guestcontrol wiki-ubuntu run `
                    --exe /usr/bin/sudo `
                    --username vagrant `
                    --password vagrant `
                    --wait-stdout `
                    -- -n /bin/bash /tmp/configure-ubuntu-network.sh

                if ($LASTEXITCODE -eq 0) {
                    Write-Output "Ubuntu network configured"
                    return
                }
            }
        }

        Start-Sleep -Seconds 5
    }

    throw "Ubuntu network configuration timed out"
}

try {
    terraform apply -parallelism=1

    if ($LASTEXITCODE -ne 0) {
        throw "Terraform apply failed"
    }

    Wait-Job $networkJob | Out-Null
    Receive-Job $networkJob

    if ($networkJob.State -ne "Completed") {
        throw "Network configuration failed"
    }
}
finally {
    Stop-Job $networkJob
    Remove-Job $networkJob
}