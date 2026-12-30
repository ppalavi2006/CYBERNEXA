CYBERNEXA : AI-Powered Indian Cyber Safety & Consumer Rights Assistant

CYBERNEXA is an AI-powered assistant designed to help people in India understand and respond to cyber fraud, online scams and consumer-related problems.
It provides simple, actionable guidance for situations such as UPI fraud, phishing, OTP scams, fake job offers, online payment fraud, defective products and refund disputes.
The application uses a fine-tuned Large Language Model (LLM), a Streamlit frontend and a FastAPI backend to provide responses tailored to Indian cyber-safety and consumer protection needs.

Project Overview

| Detail | Description |
|---|---|
| Project Name | CYBERNEXA |
| Project Type | AI-Based Cyber Safety Assistant |
| Primary Focus | Indian Cyber Safety and Consumer Rights |
| Frontend | Streamlit |
| Backend | FastAPI |
| AI Model | Qwen2.5-3B-Instruct |
| Fine-Tuning | LoRA Adapter |
| Model Execution | Google Colab (remote GPU runtime) |
| Language | Python |

<img width="1917" height="867" alt="image" src="https://github.com/user-attachments/assets/07273591-d960-43a4-9648-86f3d86bb434" />

<img width="1917" height="872" alt="image" src="https://github.com/user-attachments/assets/0bdd4ee3-bb84-45a1-9e8d-4300d5a68290" />

Objectives
- Provide accessible guidance for common cyber fraud situations.
- Help users understand the immediate steps to take after online financial fraud.
- Guide users towards official Indian cybercrime reporting channels.
- Assist with consumer complaints, refund issues and defective products.
- Reduce the risk of users sharing sensitive banking information.
- Provide responses that are concise, practical and relevant to Indian users.

Key Features

| Feature | Description |
|---|---|
| AI Chat Assistant | Interact with the assistant using natural language. |
| Fine-Tuned Model | Uses a LoRA-adapted model for CYBERNEXA-specific responses. |
| Base Model Comparison | Compare responses from the base and fine-tuned models. |
| Cyber Fraud Guidance | Provides guidance for UPI fraud, phishing, OTP scams and online scams. |
| Consumer Rights Support | Helps with refund, defective product and service-related complaints. |
| Sensitive Information Detection | Detects messages that may contain OTPs, PINs, CVVs and banking details. |
| Official Resources | Provides relevant government websites and helpline information. |
| Conversation History | Maintains conversation context during the session. |
| Light and Dark Themes | Allows users to switch between two interface themes. |
| Backend Health Check | Checks whether the backend service is reachable and ready. |

Technologies Used

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| Streamlit | Frontend and user interface |
| FastAPI | Backend API |
| PyTorch | Deep learning framework |
| Hugging Face Transformers | Language model loading and inference |
| PEFT / LoRA | Fine-tuned model adapter |
| HTTPX | Frontend-backend communication |
| Pydantic | API request and response validation |
| Google Colab | Remote model execution |
| ngrok | Exposing the remote backend through an accessible URL |

System Architecture

CYBERNEXA follows a frontend-backend architecture.

```text
             USER
               |
               v
      STREAMLIT FRONTEND
       (User Interface)
               |
               v
        FASTAPI BACKEND
               |
               v
       SAFETY VALIDATION
               |
        +------+------+
        |             |
     Unsafe         Safe
        |             |
        v             v
   Warning       AI MODEL
                      |
                +-----+-----+
                |           |
             Base Model   LoRA Model
                |           |
                +-----+-----+
                      |
                      v
             RESPONSE GENERATION
                      |
                      v
              OFFICIAL RESOURCES
                      |
                      v
              STREAMLIT FRONTEND
                      |
                      v
                    USER
```

Model execution: The fine-tuned model is executed using a Google Colab runtime rather than placing the entire inference workload on the local laptop. The Streamlit frontend communicates with the remote backend through its configured API URL.

How It Works

1. The user opens the CYBERNEXA application.
2. The user enters a question about a cyber scam or consumer complaint.
3. The frontend sends the question and conversation history to the FastAPI backend.
4. The backend checks the message for potentially sensitive information.
5. If the message passes the safety check, the selected AI model generates a response.
6. The backend adds safety reminders and official resource information.
7. The generated response is displayed in the frontend.

Official Indian Resources

CYBERNEXA provides access to important Indian reporting and consumer-support channels.

| Resource | Purpose | Contact |
|---|---|---|
| National Cyber Crime Reporting Portal | Report online cybercrime | [cybercrime.gov.in](https://cybercrime.gov.in/) |
| Cyber Fraud Helpline | Report financial cyber fraud | **1930** |
| National Consumer Helpline | Consumer complaints and disputes | **1915** |
| Consumer Helpline Website | Register consumer complaints | [consumerhelpline.gov.in](https://consumerhelpline.gov.in/) |
| e-Jagriti | Consumer dispute services | [e-jagriti.gov.in](https://e-jagriti.gov.in/) |

Project Structure

```text
CYBERNEXA/
│
├── backend/
│   ├── api/
│   │   └── routes.py
│   │
│   ├── models/
│   │   └── mock_model.py
│   │
│   ├── resources/
│   │   └── official_resources.json
│   │
│   ├── schemas/
│   │   └── chat.py
│   │
│   ├── services/
│   │   ├── lora_engine.py
│   │   ├── safety.py
│   │   ├── resources.py
│   │   └── inference.py
│   │
│   ├── config.py
│   └── main.py
│
├── frontend/
│   ├── app.py
│   ├── api_client.py
│   └── requirements.txt
│
├── tests/
│   └── test_api.py
│
├── .env.example
├── requirements.txt
└── README.md
```

Important Files

| File | Responsibility |
|---|---|
| `frontend/app.py` | Main user interface, chat functionality and themes |
| `frontend/api_client.py` | Handles communication with the backend |
| `backend/main.py` | Initializes the FastAPI application |
| `backend/api/routes.py` | Defines chat, comparison and health endpoints |
| `backend/services/lora_engine.py` | Loads the base model and fine-tuned adapter |
| `backend/services/safety.py` | Detects potentially sensitive information |
| `backend/services/resources.py` | Handles official resource information |
| `backend/resources/official_resources.json` | Stores official reporting resources |
| `tests/test_api.py` | Contains API tests |

Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/ppalavi2006/CYBERNEXA
cd CYBERNEXA
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
```

Activate it:

**Windows:**
```bash
venv\Scripts\activate
```

**Linux / macOS:**
```bash
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure the Frontend

Create a `.env` file inside the `frontend` directory.

```env
API_BASE_URL=http://127.0.0.1:8000
```

For remote deployment, replace this URL with the active backend URL exposed through the Colab runtime.

### 5. Start the Backend

The backend requires a compatible CUDA environment and the configured base model and LoRA adapter.

From the project root, run:

```bash
uvicorn backend.main:app --host 0.0.0.0 --port 8000
```

For the remote Colab setup, start the backend in the configured Colab environment and expose its API through the configured tunnel.

### 6. Start the Frontend

Open another terminal and run:

```bash
streamlit run frontend/app.py
```

The application will open in your browser.

**Note:** The commands above describe the local setup. For the project's remote inference setup, the Colab backend must be running and the frontend's `API_BASE_URL` must point to its active exposed URL.

API Endpoints

The FastAPI backend provides the following endpoints:

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Checks the backend root response |
| GET | `/health` | Checks model readiness and backend status |
| POST | `/chat` | Generates an AI response |
| POST | `/compare` | Compares base and fine-tuned model responses |

Example Chat Request

```json
{
  "message": "What should I do if I experience UPI fraud?",
  "history": []
}
```

API Documentation

When the backend is running, the interactive API documentation is available at:

```text
http://localhost:8000/docs
```

Testing

The project includes API tests for basic functionality.

| Test Case | Expected Behaviour |
|---|---|
| Backend health check | Returns backend status |
| UPI fraud query | Includes the 1930 reporting channel |
| Consumer complaint query | Includes the 1915 helpline |
| Sensitive information | Blocks messages containing detected sensitive details |
| Empty message | Rejects invalid input |

Run the tests using:

```bash
pytest
```

Safety Considerations

- The application checks for potentially sensitive numerical information.
- Users are reminded not to share OTPs, UPI PINs, passwords or CVVs.
- Official reporting resources are provided for further assistance.
- AI-generated responses should be verified through the relevant official authorities.

Limitations

- The AI model may occasionally generate inaccurate or incomplete information.
- Model inference depends on the availability of the remote runtime.
- The Google Colab session and exposed API URL must remain active for remote inference.
- The application is an informational assistant and does not directly file complaints or process refunds.
- The project does not replace official cybercrime reporting channels, banks or legal professionals.

 Future Improvements

- Add support for regional Indian languages.
- Improve the accuracy of cyber-fraud detection and response generation.
- Expand the fine-tuning dataset with more Indian cybercrime and consumer complaint scenarios.
- Add more verified government resources.
- Improve deployment reliability and reduce inference latency.
- Introduce additional safety and response-validation mechanisms.

Project

CYBERNEXA – AI-Powered Indian Cyber Safety & Consumer Rights Assistant
Domain - Artificial Intelligence, Cyber Security and Consumer Rights
Developed to make cyber-safety information and consumer-rights guidance more accessible, understandable and actionable for Indian users.

Project Contributors

Project Repository: https://github.com/ppalavi2006/CYBERNEXA

| S. No. | Name | 
|:---:|---|---|
| 1 | Meenakshi Devi D | 
| 2 | Pallavi S Undi   | 
| 3 | Paras Gorwade    | 
| 4 | Nirjala Chauhan  |
| 5 | Nithyashree G    |
| 6 | Mohammed Faiz    |

Disclaimer

CYBERNEXA is an educational and informational project. Its responses are AI-generated and should not be considered official legal, financial or government advice. For actual cybercrime incidents and consumer complaints, users should contact the appropriate official authorities.

