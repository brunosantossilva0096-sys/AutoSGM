@echo off
echo 🚀 AUTO SGM OCR - INSTALADOR AUTOMÁTICO
echo =====================================
echo.

echo 🔍 Verificando Python...
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python não encontrado!
    echo Por favor, instale o Python 3.8 ou superior:
    echo https://www.python.org/downloads/
    pause
    exit /b 1
)

echo ✅ Python encontrado

echo.
echo 📦 Instalando dependências...
pip install -r requirements.txt

if errorlevel 1 (
    echo ❌ Erro ao instalar dependências!
    pause
    exit /b 1
)

echo ✅ Dependências instaladas com sucesso

echo.
echo 🔍 Verificando Tesseract OCR...
tesseract --version >nul 2>&1
if errorlevel 1 (
    echo ⚠️ Tesseract OCR não encontrado!
    echo Baixe e instale em: https://github.com/UB-Mannheim/tesseract/wiki
    echo Escolha o idioma português durante a instalação
    echo.
    set /p continue="Deseja continuar mesmo assim? (S/N): "
    if /i not "%continue%"=="S" (
        pause
        exit /b 1
    )
) else (
    echo ✅ Tesseract OCR encontrado
)

echo.
echo 📁 Criando diretórios necessários...
if not exist "screenshots" mkdir screenshots
if not exist "logs" mkdir logs
if not exist "reports" mkdir reports
if not exist "processed_images" mkdir processed_images

echo ✅ Diretórios criados

echo.
echo 🎉 Instalação concluída com sucesso!
echo.
echo 📋 PRÓXIMOS PASSOS:
echo 1. Execute o comando: python main_ocr.py
echo 2. Configure o caminho do SGM na aba "Configuração"
echo 3. Selecione uma pasta com imagens de documentos
echo 4. Clique em "Iniciar Processamento"
echo.
echo 📖 Consulte o README.md para mais informações
echo.

pause
