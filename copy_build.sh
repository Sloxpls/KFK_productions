cd C:\Users\jim\Desktop\KFK_productions\frontend
npm run build
cp -r dist/assets ../musicsite/static/
cp dist/index.html ../musicsite/templates/
cd ..
python manage.py migrate
python manage.py runserver