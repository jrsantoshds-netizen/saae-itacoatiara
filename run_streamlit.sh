#!/bin/bash

# Script para executar a aplicação Streamlit na rede

echo "🚀 Iniciando SAAE Streamlit..."
echo ""

# Cores
GREEN='\033[0;32m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Obter IP local
if [[ "$OSTYPE" == "darwin"* ]]; then
    IP=$(ifconfig | grep "inet " | grep -v 127.0.0.1 | head -1 | awk '{print $2}')
else
    IP=$(hostname -I | awk '{print $1}')
fi

echo -e "${BLUE}📍 IP Local: ${GREEN}${IP}${NC}"
echo -e "${BLUE}🌐 Acesse em: ${GREEN}http://${IP}:8501${NC}"
echo ""

# Executar Streamlit
streamlit run app_streamlit.py --server.address 0.0.0.0 --server.port 8501
