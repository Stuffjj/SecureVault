\# 🔐 SecureVault



\### Secure File Encryption and Decryption Tool



SecureVault is a Python-based file encryption and decryption application built using Flask and AES-256-GCM. It helps protect files through password-based encryption and authenticated decryption.



\## 🚀 Features



\- AES-256-GCM authenticated encryption.

\- PBKDF2-HMAC-SHA256 password-based key derivation.

\- Secure file encryption and decryption.

\- Password strength validation.

\- File integrity and tampering detection.

\- CSRF protection.

\- File upload size restrictions.

\- Unique filenames for generated files.

\- Activity history and operation logging.

\- Download validation.

\- Automatic temporary file cleanup.

\- SQLite database integration.

\- Responsive web dashboard.



\## 🛠️ Technology Stack



| Technology | Purpose |

|---|---|

| Python | Backend programming |

| Flask | Web framework |

| AES-256-GCM | File encryption |

| PBKDF2-HMAC-SHA256 | Key derivation |

| SQLite | Database |

| Flask-SQLAlchemy | Database integration |

| Flask-WTF | CSRF protection |

| HTML, CSS, JavaScript | Frontend |

| Pytest | Automated testing |



\## 📁 Project Structure



```text

SecureVault/

│

├── app.py

├── requirements.txt

├── .gitignore

│

├── crypto/

│   ├── encrypt.py

│   └── decrypt.py

│

├── database/

│   └── db.py

│

├── routes/

│   ├── encryption.py

│   └── decryption.py

│

├── templates/

│   └── index.html

│

├── static/

│   └── style.css

│

├── tests/

│   ├── conftest.py

│   └── test\_\*.py

│

├── uploads/

├── encrypted\_files/

└── decrypted\_files/

```



\## ⚙️ Installation



\### 1. Clone the repository



```bash

git clone https://github.com/Stuffjj/SecureVault.git

cd SecureVault

```



\### 2. Create a virtual environment



```bash

python -m venv .venv

```



\### 3. Activate the environment



Windows PowerShell:



```powershell

.\\.venv\\Scripts\\Activate.ps1

```



\### 4. Install dependencies



```bash

pip install -r requirements.txt

```



\### 5. Configure the Flask secret key



Windows PowerShell:



```powershell

setx FLASK\_SECRET\_KEY (python -c "import secrets; print(secrets.token\_hex(32))")

```



Open a new PowerShell window and activate the virtual environment again.



\### 6. Run the application



```bash

python app.py

```



Open your browser:



```text

http://127.0.0.1:5000

```



\## 🔒 Security Implementation



\- AES-256-GCM authenticated encryption.

\- PBKDF2-HMAC-SHA256 with 600,000 iterations.

\- Random 16-byte salt and 12-byte nonce.

\- Authentication tag validation.

\- CSRF protection.

\- Password complexity enforcement.

\- Temporary upload cleanup.

\- Environment-based Flask secret key.

\- Git exclusions for sensitive files and generated data.



\## 🧪 Testing



Run the automated test suite:



```bash

python -m pytest -v

```



\*\*Current test result:\*\* 23 tests passed.



\## ⚠️ Security Notice



SecureVault is currently a local development project.



It has not yet been independently security-audited or prepared for production deployment. Additional access-control, storage, and production security improvements are required before exposing it to multiple users or the public internet.



\## 👨‍💻 Developer



\*\*Sujan\*\*



GitHub: https://github.com/Stuffjj



Project: https://github.com/Stuffjj/SecureVault



\---



\*SecureVault: Protecting your files through secure encryption.\*

