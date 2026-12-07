@echo off
cd /d "%~dp0.."
set "PYTHONPATH=%CD%\src"
python -m unittest discover -s tests -p "test_encrypter.py" -v
echo.
pause