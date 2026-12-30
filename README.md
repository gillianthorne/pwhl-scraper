A scraper built for my VPS to run nightly (I have it set up for 7AM EST, midnight would conflict with west coast games and I want an insane buffer in case of playoff games like 5OT)

To set it up (detailed for beginners):
1. Clone the repo with `git clone https://github.com/gillianthorne/pwhl-scraper.git`
2. Move into the directory, then create a virtual environment with `python -m venv venv`
3. Run the virtual environment (Linux is `source venv/bin/activate` and Windows is `venv/Scripts/Activate`)
4. Install required packages with `pip install -r requirements.txt`
5. Make a copy of .env.example as .env and fill out all fields with your own data.
6. Run the script from the root folder (i.e. /pwhl-scraper, NOT /pwhl-scraper/app) using `python -m app.main`. You might need to run `python3 -m app.main` depending on your python installation.


If you have a Raspberry Pi or Linux server (or something that is online 24/7), you can use crontab to run it on a schedule.
1. Create a Bash script to run your virtual environment, run your Python script, and deactivate the virtual environment. 
2. Run `crontab -e`
3. Add your Bash script to crontab. 
