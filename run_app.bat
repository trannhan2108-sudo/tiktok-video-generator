@echo off
echo Dang cai dat cac thu vien can thiet...
pip install -r requirements.txt

echo.
echo Dang khoi dong ung dung...
echo Truy cap http://localhost:8000 tren trinh duyet
echo.
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
pause
