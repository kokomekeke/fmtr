# Install

1. pip install virtualenv .env
2. source .env/bin/activate
3. pip install -r requirements.txt
4. mkdir db
5. python manage.py dbseed --env=development
6. /fmeter/app/static$ npm install
7. python manage.py runserver --env=development --workstation=tarnok

## For windows only
https://github.com/cztomczak/cefpython/issues/359
1. install vc_redist.x86.exe for gui
* taskkill /F /pid <i>process_id</i>