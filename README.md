# Szükséges programok/komponensek
1. git - verziókövető rendszer
2. python 3.6
3. pip - python csomagkezelő
4. virtualenv - python virtuális környezet, hogy a csomagokat lokálisan lehessen telepíteni a project könyvtárába. A virtualenv telepítésekor figyelni kell rá, hogy a python 3.5-ös verziójához tartozó pip-el telepítsük.
5. node és npm - Node Package Manager. Az alkalmazás frontendjének beüzemeléséhez van szükség rá. A legújabb verzió használata ajánlott!
6. postgre sql - az adatok tárolására szolgáló adatbázis
7. pyvisa - a műszerekkel való kommunikációt végzi
8. Windows rendszeren érdemes a git-tel együtt a git bash-t is feltelepíteni. Git bash értelmezni tudja a linux-os parancsokat is. A git bash-t célszerű Rendszergazdaként futtatni, hogy minden jogosultsághoz kötött parancsot el lehessen érni, és le lehessen futtatni.
9. Amennyiben a forráskódot módosítani kell, szükség lesz egy python programozására alkalmas IDE-re. (pl: PyCharm)

# Telepítés
A telepítéshez szükséges szoftverek/parancssori alkalmazások az előbbi pontban kerültek felsorolásra. Mivel ezek telepítése a célrendszertől függően (Windows, Linux, Mac) eltérnek, ezért arra ez a dokumentáció nem tér ki. Célszerű az egyes alkalmazások online dokumentációját felkeresni, és az ott leírtaknak megfelelően eljárni.

A telepítés javarészét terminálban kell végezni. Ennek megfelelően a lenti parancsokat kell sorrendben futtatni.

A project git-el van verziókövetve. A remote repository Bitbucket-en található (https://bitbucket.org/fmeter/fmeter) Azonban a project privát így csak azok a regisztrált userek féherhetnek hozzá, akiknek adtak jogot hozzá.

A telepítés alatt stabil internetkapcsolatra van szükség!

1. `cd [a telepítés helye]` - abba a könyvtárba kell belépni ahová telepíteni szeretnénk a szoftvert. Amennyiben a könyvtár még nem létezik létre kell hozni, és utána kell belelépni.
2. `git clone https://[user_neve]@bitbucket.org/fmeter/fmeter.git .` - a remote minden usernek más. A pontos url-t a project overview oldalán lehet megtalálni. Ha esetleg az url mellett található lenyíló SSH-ra van állítva akkor azt át kell állítani HTTPS-re, és az amellett megjelenő url-t kell használni a parancsban. A parancs futtatása után meg kell majd adni a user-hez tartozó felhasználó nevet. Továbbiakban git-es parancsok futtatása során többször is kérheti majd a jelszót.
3. `mkdir logs` - Log mappa létrehozása
4. `git status` futtatásával meg kell győződni róla hogy az aktuális branch `origin/master`. Amennyiben ez nem így van, akkor futtatni kell a `git checkout master` parancsot.
5. `cd app/static/`
6. `npm install` - a frontend assetek telepítése
7. `cd ../..` - vissza kell lépni a project gyökerébe
8. `virtualenv venv` - létrehozza a python packegek telepítéséhez szükséges könyvtárat, amibe bemásolja a megfelelő python verziót is.
   /a a venv python 3 'virtualenv -p python3 venv'
9. `source venv/bin/activate` - activálja a virtuális környezetet. Mindig aktívnak kell lennie fejlesztés és szoftver futtatás közben. Ez a parancs Windowson másképp néz ki. További információ: https://virtualenv.pypa.io/en/stable/userguide/
    /a nem felettlen kell a venv et hasznalni, ha minden fel van telepitve akkor valos kornyezetben is jol fut, en igy hasznalom - Bertalan
10. `python -V` - kiírja a jelenlegi python verziót. Minimum 3.5-nek kell lennie.
11. `pip -V` - kiírja a pip verzióját, illetve hogy melyik pythonnal fut. Minimum 3.5-nek kell lennie a python verziónak.
12. `pip install -r requirements.txt` - python packagek telepítése

### Felhasználói felület

13. Be kell lépni a statikus gyökérkönyvtárba: `cd fmeter/static`, ha az forrrás gyökér mappájában vagyunk
14. Buildelni kell a JS frontend-et `npm run rollup:linux` Windows rendszer esetén pedig `npm run rollup:windows`


15. `python manage.py dbseed --env=[environment]` - lefuttatja az adatbázis migrálását. Létrehozza a schemákat. FONTOS: ha az adatbázis már migrálva lett, és vannak benne adatok, akkor ez a parancs kérdés nélkül törli őket, és egy teljesen új, üres adatbázist hoz létre. 

### Szerver indítás

16. `python manage.py runserver --env=[environment] --workstation=[workstation_slug]` - Elindítja a lokális webservert a `http://127.0.0.1:5000/` címen. 
    Böngészőben a böngészősávba beillesztve a címet, már be kell, hogy töltődjön a felület.
17. /a amikor pycharmból futtatjuk 'runserver --env=developement --workstation=tarnok -q=5 (khrh-->5, urh-->2, default=5)'

# PostgreSQL

## Beüzemelés - Linux rendszereken
1. Ubuntu 18.10-on elöször hozzá kell adni a PostgreSQL Apt Repository-t:

``sudo sh -c 'echo "deb http://apt.postgresql.org/pub/repos/apt/ `lsb_release -cs`-pgdg main" >> /etc/apt/sources.list.d/pgdg.list'``

`wget -q https://www.postgresql.org/media/keys/ACCC4CF8.asc -O - | sudo apt-key add -`

2. `sudo apt install postgresql-9.5 postgresql-contrib-9.5`
3. `sudo -i -u postgres`
4. `createuser --interactive`
    * Enter name of role to add: `fmeter`
    * Shall the new role be a superuser? (y/n) `y`
5. `psql`
    * `ALTER USER fmeter WITH PASSWORD 'qwe123';`
    * `\q`
6. `createdb fmeter --owner=fmeter`
7. `createdb fmeter_dev --owner=fmeter`
8. `exit`

## Adatbázis törlése
Az alábbi parancsok törlik az adatbázist az összes mentett adattal együtt!

1. `sudo -i -u postgres`
2. `dropdb fmeter`

## Adatbázis migrációja
Az első indítás előtt mindenképpen szükséges lefuttatni.

Futtatása a következő paranccsal történik:
`python manage.py dbseed --env=[environment]`

A futás közben az `app/dbseeder.py`-ban található rekordok insertálásra kerülnek, így az adatbázis tartalmazni fog egy minimális rekord szettet amivel már el tud indulni. 

Amennyiben változik az adatbázis schema-ja (`app/models.py`-ban bármelyik model megváltozik), újra kell futtatni a migrációt.

FONTOS: ha az adatbázis már migrálva lett, és vannak benne adatok, akkor ez a parancs kérdés nélkül törli őket, és egy teljesen új, üres adatbázist hoz létre. 

# Hangjelzések

1. A `pyaudio` csomaghoz telepíteni kell annak Linux OS csomagját is:

```bash
sudo apt-get install libasound-dev portaudio19-dev libportaudio2 libportaudiocpp0
```

2. Előfordul, hogy a pip nem tudja telepíteni a pyaudio-t, ezt ezzel a paranccsal orvosolhatjuk:
```bash
python -m pip install -U pip setuptools
```

# Export képek

1. A `matplotlib` csomaghoz telepíteni kell annak Linux OS csomagját is:

```bash
sudo apt-get install python3-tk
```

## Hasznos program

DBeaver - Adatbáziskezelő

Letöltés és telepítési információ: https://dbeaver.jkiss.org/download/
Java futtatókörnyezet szükséges hozzá.

# Kapcsolók
A program futtatásakor több kapcsolót is meg lehet adni az alábbiak szerint:

- `env=[production, development]`: Azt határozza meg, hogy milyen környezetben induljon a szoftver. 
    - production: Éles környezet. Pyvisa-n keresztül kommunikál a bekonfigurált eszközökkel, a róluk érkező éles adatokat dolgozza fel, menti adatbázisba, és jeleníti meg.
    - development: Teszteléshez és fejlesztéshez kialakított környezet. A mérések futtatása során generált (általában random) adatokkal dolgozik. Nem kommunikál a pyvisával, és nem nyit kapcsolatot egyik műszer felé sem. Ettől függetlenül minden funkció elérhető benne. 
- `workstation=[workstation_slug]`: a `workstations` táblában tárolt rekordok egyikének a slug mezője. Ezt a beállítást a rendszer több helyen is használja, pl ahhoz, hogy megállapítsa, hogy mely mérőeszközök vannak bekonfigurálva, és képessek a mérésre. Az adatbázis migrációja során létrejön egy default workstation melynek slugja `tarnok`.

# Konfiguráció

Az előző pontban kifejtett `environment` kapcsolónak megfelelően többféle konfiguráció is megadható. A konfigurációk a `config.py`-ban találhatók. 

Ez a file tartalmazza az adatbázis kapcsolódásához szükséges beállításokat.

-------

**For windows only - development feature - Do not use!** 
https://github.com/cztomczak/cefpython/issues/359
1. install vc_redist.x86.exe for gui
* taskkill /F /pid <i>process_id</i>

# Fordítás
Fordítás Flask-Babel használatával történik

bővebben: https://pythonhosted.org/Flask-Babel/

Fordítandó stringek keresése a projektben:
```bash
pybabel extract -F babel.cfg -o messages.pot .
```

Új nyelv felvétele 
```bash
pybabel init -i messages.pot -d fmeter/translations -l hu
```
2
Új stringek felvétele a fordítandók közé
```bash
pybabel update -i messages.pot -d fmeter/translations
```

Nyelvi fájlok fordítása használathoz:
```bash
pybabel compile -d fmeter/translations
```


# Tesztelés

A teszteléshez telepíteni kell:

```bash
pip install requirements-dev.txt
```

Unit-tesztek futtatása:

```bash
pytest --verbose --junit-xml testresults.xml
```

Tesztek futtatása lefedettség információkkal:

```bash
coverage run -m pytest
```

Teszt lefedettségi jelentése:

```bash
python -m coverage xml -i -o ./coverage.xml
```

Lintelés:

```bash
pylint --disable=C fmeter || true
```