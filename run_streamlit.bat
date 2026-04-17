@echo off
REM Script para executar a aplicação Streamlit na rede (Windows)

echo.
echo 🚀 Iniciando SAAE Streamlit...
echo.

echo 📍 IP Local:
ipconfig | findstr /R "IPv4"
echo.

echo 🌐 Acesse em: http://[seu_ip]:8501
echo.

REM Executar Streamlit
streamlit run app_streamlit.py --server.address 0.0.0.0 --server.port 8501

pause
