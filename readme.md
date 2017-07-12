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

## Install PostgreSQL for Linux
1. sudo apt install postgresql-9.5 postgresql-contrib-9.5
2. sudo -i -u postgres
3. createuser --interactive
    * Enter name of role to add: fmeter
    * Shall the new role be a superuser? (y/n) y
4. psql
    * ALTER USER fmeter WITH PASSWORD 'qwe123';
5. \q
6. createdb fmeter --owner=fmeter
7. exit

## Drop PostgreSQL db
1. sudo -i -u postgres
2. dropdb fmeter