#!/usr/bin/env bash
set -euo pipefail

# k9s (détecte automatiquement amd64 ou arm64)
ARCH=$(dpkg --print-architecture)
curl -sL "https://github.com/derailed/k9s/releases/latest/download/k9s_Linux_${ARCH}.tar.gz" \
  | tar xz -C /tmp k9s
sudo mv /tmp/k9s /usr/local/bin/

# Alias et autocomplétion kubectl
echo 'alias k=kubectl' >> ~/.bashrc
echo 'source <(kubectl completion bash)' >> ~/.bashrc
echo 'complete -o default -F __start_kubectl k' >> ~/.bashrc
