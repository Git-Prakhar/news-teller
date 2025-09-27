## News Teller

An AI-powered news summarization and audio generation agent that fetches the latest news, summarizes it, converts it to speech, and sends it via Telegram (for now) through Gradio. <b>The scheduling part is yet to be implemented.</b>

### Features

- Uses Gradio for the user interface where users can select all the necessary options and submit.
- Scrapes news articles from NDTV or Time of India.
- User can choose the preferred language and voice for the news summary.
- Summarizes articles through Gemini using LangChain.
- Converts summaries to speech using Kokoro or Google TTS.
- Sends the audio summaries to users via a Telegram bot.

### Runnable Files

- `app.py`: Main application file that runs the Gradio interface.
- `telegram_bot.py`: Runs the Telegram bot to get ChatID on `/chatid` command on Telegram.

### Setup Instructions

1. Clone the repository:
   ```bash
   git clone https://github.com/Git-Prakhar/news-teller.git
   cd news-teller
   ```
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Create a `keys.json` file in the root directory with the following structure:
   ```json
   {
     "TELEGRAM_BOT_TOKEN": "your_telegram_bot_token",
     "GOOGLE_API_KEY": "your_google_api_key"
   }
   ```
4. Create two empty files inside the `data` folder:

   - `userConfig.json`
   - `userData.json`

5. Important Files:

   - `keys.json`: Store your API keys here.
   - `data/config.json`: Consists of all the configurations for the bot.
   - `data/corrector.json`: Contains all the UI text for the bot.

6. Run the Gradio Interface and Telegram Bot:
   - In one terminal, run: (This will start the Gradio interface)
     ```bash
     python app.py
     ```
   - In another terminal, run: (This will start the Telegram bot to get ChatID on `/chatid` command)
     ```bash
       python telegram_bot.py
     ```

### Future Improvements

- Implement scheduling to send news summaries at user-defined intervals.
- Add more news sources and languages.
- Enhance the user interface for better usability.

### Possible Issues
- Ensure that all API keys are correctly set in the `keys.json` file.
- If you encounter issues related to `modelrunner.py`, try placing your google API key directly in the code as a temporary workaround.

### Note: If you face any issues, please open an issue on the GitHub repository.