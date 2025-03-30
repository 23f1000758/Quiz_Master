# QuizApp
QuizApp is a web platform that allows users to take quizzes on various topics. This project focuses on providing an interactive and user-friendly quiz experience.

See Live at: [\[Deployment Link\]](https://quiz-master-kohl.vercel.app/)

## Installation
### Create a virtual environment
```bash
python3 -m venv venv
```
### Activate the virtual environment
```bash
source venv/bin/activate
```
(On Windows, use `venv\Scripts\activate` instead.)

### Install the required packages
```bash
pip install -r requirements.txt
```

``

## Running the App
```bash
python app.py
```
Or on Windows, simply run the batch file:
```bash
flask run
```
Or if you want to automatic reload when file changes:
```bash
python auto_reload.py
```




Or create your own account by signing up.

### For Admins:
- Adminname: `admin@example.com`  
- Password: `adminpass`



## Directory Structure

- `Controller/` - Model and Controller classes
- `Model/` - Database-related classes
- `static/` - Static files (CSS, JS, images)
- `templates/` - HTML templates
- `app.py` - Main application script

