# Generate cert and key for localhost and 127.0.0.1
mkcert -key-file key.pem -cert-file cert.pem localhost 127.0.0.1

# Copy key.pem to privkey.pem
Copy-Item key.pem privkey.pem -Force

# Get mkcert CA root folder
$caroot = mkcert -CAROOT

# Concatenate cert.pem and rootCA.pem to fullchain.pem
Get-Content cert.pem, "$caroot\rootCA.pem" | Set-Content fullchain.pem

# Remove key.pem and cert.pem (optional cleanup)
Remove-Item key.pem, cert.pem -Force

Write-Host "✅ SSL files generated for localhost and 127.0.0.1:"
Write-Host " - privkey.pem"
Write-Host " - fullchain.pem"
