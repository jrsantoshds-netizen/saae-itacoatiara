#!/usr/bin/env python
"""
Script de inicialização para executar Streamlit em rede
"""
import subprocess
import socket
import os
import sys
from pathlib import Path

def get_local_ip():
    """Obtém o IP local da máquina"""
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return "localhost"

def main():
    print("\n" + "="*50)
    print("🚀 SAAE - Sistema de Gestão (Streamlit)")
    print("="*50 + "\n")
    
    local_ip = get_local_ip()
    port = 8501
    
    print(f"📍 IP Local: {local_ip}")
    print(f"🌐 Acesse em: http://{local_ip}:{port}")
    print("\nPara acessar de outro computador na rede:")
    print(f"   http://{local_ip}:{port}\n")
    print("Pressione Ctrl+C para parar o servidor\n")
    print("="*50 + "\n")
    
    # Mudar para o diretório do projeto
    os.chdir(Path(__file__).parent)
    
    # Executar Streamlit
    try:
        subprocess.run([
            sys.executable, "-m", "streamlit", "run",
            "app_streamlit.py",
            "--server.address", "0.0.0.0",
            "--server.port", str(port)
        ])
    except KeyboardInterrupt:
        print("\n\n✅ Servidor Streamlit encerrado.")
        sys.exit(0)

if __name__ == "__main__":
    main()
