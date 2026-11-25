# Staplr - The Smarter AI Assistant


## 🚀 About Staplr

Remember Clippy? We’re bringing it back—better, smarter, and open-source!

Staplr is an AI-powered assistant designed to enhance productivity by providing real-time suggestions, automation, and assistance in various tasks like document handling, email writing, and exploratory data analysis.

## ✨ Features

- 📢 **Text-to-Speech:** Speaks any text, or reads Word and CSV files aloud in the background. Stop ends it after the current sentence.
- ⏰ **Reminders & Events:** Reminders are spoken and shown on screen while Staplr is open.
- 📊 **EDA Analysis:** Summary statistics, missing values and a correlation heatmap for CSV files.
- ✉️ **Email Assistance:** 11 ready-made email templates and phrase completion.
- 📂 **File Handling:** Reads DOCX and CSV files.
- 💬 **AI Chat:** Answers anything else with Mistral, running locally through Ollama (optional).
- 🆘 **Help Menu:** Shows every command inside the app.

### What to type

| To do this | Type |
|---|---|
| Speak text | `Speak hello there` |
| Read the attached file | `Read this file` |
| Set a reminder | `Remind me of lunch at 1:30 pm` |
| Add an event | `Add event team meeting at 15:00` |
| Get an email template | `Write a leave request email` |
| Finish a phrase | `Complete please find attached` |
| Analyse a CSV | `Perform EDA on this file` |

## 🛠️ Installation

### 1️⃣ Clone the Repository

```sh
 git clone https://github.com/K-a-y-D-e-e/Staplr.git
 cd Staplr
```

### 2️⃣ Install Dependencies

**Windows:** just double-click `run_staplr.bat`. The first run installs everything into a `.venv` folder, and after that it starts Staplr straight away.

**Manually:** make sure you have Python installed (>=3.9), then run:

```sh
pip install -r requirements.txt
```

### 3️⃣ Install & Setup Ollama

Ollama is only needed for AI chat. Reminders, speech, file reading, EDA and email templates work without it.

1. **Download and install Ollama:** [Ollama Download](https://ollama.com/download)
2. Open **Windows PowerShell** and run:
   ```sh
   ollama pull mistral
   ```
3. Keep the Ollama app running in the background. If it isn't running, start it with `ollama serve`.

## ▶️ Running Staplr

Double-click `run_staplr.bat`, or run the UI script:

```sh
python staplr_ui.py
```

To use it without a window, run `python staplr.py`.

## Troubleshooting

- **"AI chat needs Ollama":** start the Ollama app, and run `ollama pull mistral` if you haven't yet. Everything else works without it.
- **"An Application Control policy has blocked this file":** Windows Smart App Control can block a file that the `ollama` Python package depends on. Staplr no longer uses that package, so make sure you have the latest version.
- **Something else went wrong:** errors are recorded in `output.log`, next to the app.

## 📸 Screenshots 
![image](https://github.com/user-attachments/assets/69848085-7585-4d59-976e-90b9e2a91b80)
![image](https://github.com/user-attachments/assets/4908c2e5-50bf-4013-8c59-b45b817b546c)


## 👨‍💻 Contributors

- **Karmadeept Sarkar** - [LinkedIn](https://www.linkedin.com/in/karmadeept-sarkar-31891627b/)
- **Jay Shejwal** - [LinkedIn](https://www.linkedin.com/in/jay-s-80187b202/)
- **Eesha Barad** - [LinkedIn](https://www.linkedin.com/in/eesha-barad-058bbb29b/)
- **Sai Ansh Batho** - [LinkedIn](https://www.linkedin.com/in/sai-ansh-batho-aa3327256/)

## 🤝 Contributing

Pull requests are welcome! For major changes, please open an issue first to discuss what you’d like to change.

## 📜 License

This project is open-source and available under the [MIT License](LICENSE).

---

Give Staplr a ⭐ if you like it!

