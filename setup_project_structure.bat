@echo off
REM ============================================================
REM Secure LAN Master-Slave Encrypted Communication System
REM Project Structure Setup Script
REM ============================================================

echo Creating Secure LAN Communication System Directory Structure...
echo.

REM Root Project Directory
cd /d "%~dp0"

REM ============================================================
REM MASTER NODE (SERVER) STRUCTURE
REM ============================================================

echo [1/10] Creating Master Node Structure...

mkdir "master_node"
mkdir "master_node\app"
mkdir "master_node\app\api"
mkdir "master_node\app\api\routes"
mkdir "master_node\app\api\middleware"
mkdir "master_node\app\core"
mkdir "master_node\app\core\security"
mkdir "master_node\app\core\encryption"
mkdir "master_node\app\core\authentication"
mkdir "master_node\app\core\certificate_authority"
mkdir "master_node\app\models"
mkdir "master_node\app\services"
mkdir "master_node\app\services\chat"
mkdir "master_node\app\services\file_manager"
mkdir "master_node\app\services\key_manager"
mkdir "master_node\app\services\audit"
mkdir "master_node\app\services\intrusion_detection"
mkdir "master_node\app\database"
mkdir "master_node\app\database\migrations"
mkdir "master_node\app\database\schemas"
mkdir "master_node\app\utils"
mkdir "master_node\app\websocket"
mkdir "master_node\app\websocket\handlers"
mkdir "master_node\config"
mkdir "master_node\logs"
mkdir "master_node\logs\audit"
mkdir "master_node\logs\security"
mkdir "master_node\logs\system"
mkdir "master_node\storage"
mkdir "master_node\storage\encrypted_files"
mkdir "master_node\storage\certificates"
mkdir "master_node\storage\keys"
mkdir "master_node\storage\temp"
mkdir "master_node\static"
mkdir "master_node\static\admin"
mkdir "master_node\templates"
mkdir "master_node\templates\admin"
mkdir "master_node\tests"
mkdir "master_node\tests\unit"
mkdir "master_node\tests\integration"
mkdir "master_node\tests\security"

REM ============================================================
REM SLAVE NODE (CLIENT) STRUCTURE
REM ============================================================

echo [2/10] Creating Slave Node Structure...

mkdir "slave_node"
mkdir "slave_node\app"
mkdir "slave_node\app\core"
mkdir "slave_node\app\core\security"
mkdir "slave_node\app\core\encryption"
mkdir "slave_node\app\core\authentication"
mkdir "slave_node\app\services"
mkdir "slave_node\app\services\chat"
mkdir "slave_node\app\services\file_viewer"
mkdir "slave_node\app\services\file_uploader"
mkdir "slave_node\app\services\key_manager"
mkdir "slave_node\app\utils"
mkdir "slave_node\app\websocket"
mkdir "slave_node\config"
mkdir "slave_node\frontend"
mkdir "slave_node\frontend\assets"
mkdir "slave_node\frontend\assets\css"
mkdir "slave_node\frontend\assets\js"
mkdir "slave_node\frontend\assets\images"
mkdir "slave_node\frontend\components"
mkdir "slave_node\frontend\components\chat"
mkdir "slave_node\frontend\components\file_viewer"
mkdir "slave_node\frontend\components\upload"
mkdir "slave_node\frontend\components\auth"
mkdir "slave_node\frontend\pages"
mkdir "slave_node\frontend\utils"
mkdir "slave_node\storage"
mkdir "slave_node\storage\certificates"
mkdir "slave_node\storage\temp"
mkdir "slave_node\logs"
mkdir "slave_node\tests"

REM ============================================================
REM SHARED LIBRARIES
REM ============================================================

echo [3/10] Creating Shared Libraries...

mkdir "shared"
mkdir "shared\crypto"
mkdir "shared\crypto\rsa"
mkdir "shared\crypto\aes"
mkdir "shared\crypto\hmac"
mkdir "shared\crypto\diffie_hellman"
mkdir "shared\protocols"
mkdir "shared\protocols\message_format"
mkdir "shared\protocols\handshake"
mkdir "shared\network"
mkdir "shared\network\discovery"
mkdir "shared\network\validation"
mkdir "shared\constants"
mkdir "shared\models"
mkdir "shared\utils"

REM ============================================================
REM DOCUMENTATION
REM ============================================================

echo [4/10] Creating Documentation Structure...

mkdir "docs"
mkdir "docs\architecture"
mkdir "docs\architecture\diagrams"
mkdir "docs\architecture\flowcharts"
mkdir "docs\api"
mkdir "docs\api\master"
mkdir "docs\api\slave"
mkdir "docs\security"
mkdir "docs\security\encryption_protocols"
mkdir "docs\security\key_management"
mkdir "docs\security\threat_model"
mkdir "docs\deployment"
mkdir "docs\user_guide"
mkdir "docs\developer_guide"
mkdir "docs\project_report"

REM ============================================================
REM SCRIPTS & AUTOMATION
REM ============================================================

echo [5/10] Creating Scripts Directory...

mkdir "scripts"
mkdir "scripts\deployment"
mkdir "scripts\testing"
mkdir "scripts\database"
mkdir "scripts\certificate_generation"
mkdir "scripts\network_setup"

REM ============================================================
REM CONFIGURATION & ENVIRONMENT
REM ============================================================

echo [6/10] Creating Configuration Directory...

mkdir "config"
mkdir "config\master"
mkdir "config\slave"
mkdir "config\network"
mkdir "config\security"
mkdir "config\certificates"

REM ============================================================
REM DATABASE
REM ============================================================

echo [7/10] Creating Database Directory...

mkdir "database"
mkdir "database\master"
mkdir "database\backups"
mkdir "database\migrations"

REM ============================================================
REM TESTS & SECURITY AUDIT
REM ============================================================

echo [8/10] Creating Test Suite Structure...

mkdir "tests"
mkdir "tests\unit"
mkdir "tests\integration"
mkdir "tests\security"
mkdir "tests\security\penetration"
mkdir "tests\security\mitm_simulation"
mkdir "tests\security\replay_attack"
mkdir "tests\performance"
mkdir "tests\load_testing"

REM ============================================================
REM DEPLOYMENT & DOCKER
REM ============================================================

echo [9/10] Creating Deployment Structure...

mkdir "deployment"
mkdir "deployment\docker"
mkdir "deployment\docker\master"
mkdir "deployment\docker\slave"
mkdir "deployment\systemd"
mkdir "deployment\nginx"

REM ============================================================
REM MONITORING & ANALYTICS
REM ============================================================

echo [10/10] Creating Monitoring Structure...

mkdir "monitoring"
mkdir "monitoring\network_traffic"
mkdir "monitoring\performance"
mkdir "monitoring\security_events"

REM ============================================================
REM Create Essential Empty Files
REM ============================================================

echo.
echo Creating essential configuration files...

REM Python __init__.py files
type nul > "master_node\__init__.py"
type nul > "master_node\app\__init__.py"
type nul > "master_node\app\api\__init__.py"
type nul > "master_node\app\api\routes\__init__.py"
type nul > "master_node\app\core\__init__.py"
type nul > "master_node\app\core\security\__init__.py"
type nul > "master_node\app\core\encryption\__init__.py"
type nul > "master_node\app\models\__init__.py"
type nul > "master_node\app\services\__init__.py"
type nul > "master_node\app\services\chat\__init__.py"
type nul > "master_node\app\services\file_manager\__init__.py"
type nul > "master_node\app\database\__init__.py"

type nul > "slave_node\__init__.py"
type nul > "slave_node\app\__init__.py"
type nul > "slave_node\app\core\__init__.py"
type nul > "slave_node\app\services\__init__.py"

type nul > "shared\__init__.py"
type nul > "shared\crypto\__init__.py"
type nul > "shared\protocols\__init__.py"
type nul > "shared\network\__init__.py"

REM Git ignore
type nul > ".gitignore"

REM Environment files
type nul > ".env.master"
type nul > ".env.slave"
type nul > ".env.example"

REM Requirements
type nul > "requirements.txt"
type nul > "requirements-dev.txt"

REM README
type nul > "README.md"

echo.
echo ============================================================
echo Project Structure Created Successfully!
echo ============================================================
echo.
echo Next Steps:
echo 1. Run 'pip install -r requirements.txt' to install dependencies
echo 2. Configure .env files for Master and Slave nodes
echo 3. Generate SSL certificates using scripts/certificate_generation
echo 4. Review documentation in docs/ folder
echo.
echo Master Node: master_node/
echo Slave Node: slave_node/
echo Shared Libraries: shared/
echo Documentation: docs/
echo.
echo ============================================================
pause
