```
██████╗ ███████╗    ████████╗ ██████╗  ██████╗ ██╗     ██╗  ██╗██╗████████╗
██╔══██╗██╔════╝    ╚══██╔══╝██╔═══██╗██╔═══██╗██║     ██║ ██╔╝██║╚══██╔══╝
██████╔╝███████╗       ██║   ██║   ██║██║   ██║██║     █████╔╝ ██║   ██║
██╔═══╝ ╚════██║       ██║   ██║   ██║██║   ██║██║     ██╔═██╗ ██║   ██║
██║     ███████║       ██║   ╚██████╔╝╚██████╔╝███████╗██║  ██╗██║   ██║
╚═╝     ╚══════╝       ╚═╝    ╚═════╝  ╚═════╝ ╚══════╝╚═╝  ╚═╝╚═╝   ╚═╝
                                                            v2 — by PeekSecurity
```

<div align="center">

![Python](https://img.shields.io/badge/Python-3.x-a855f7?style=for-the-badge&logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-web--ui-6b00c8?style=for-the-badge&logo=flask&logoColor=white)
![Termux](https://img.shields.io/badge/Termux-Android-0a0010?style=for-the-badge&logo=android&logoColor=a855f7)
![License](https://img.shields.io/badge/License-MIT-4ade80?style=for-the-badge)
![Educational](https://img.shields.io/badge/Purpose-Educational-fbbf24?style=for-the-badge)

**Arsenal de segurança educativo rodando direto no seu Android via Termux.**
*Sem root. Sem PC. Sem frescura.*

</div>

---

## ┌─[ O que é? ]

**PS.Toolkit v2** é uma interface web completa de ferramentas de segurança e pentest educativo, construída em Flask e feita para rodar 100% no **Termux** (Android). Acesse tudo pelo browser do seu celular — nenhuma dependência pesada, nenhuma lib impossível de instalar.

O visual segue o tema **terminal hacker** — fundo escuro, roxo, fonte monospace — direto ao ponto.

---

## ┌─[ Ferramentas ]

```
┌─────────────────────────────────────────────────────────────┐
│  /              →  Dashboard com todos os módulos           │
│  /exec          →  Executor de comandos Termux via browser  │
│  /dns           →  DNS Lookup + Whois + Reverse DNS         │
│  /hash          →  Gerador e verificador de hashes          │
│  /encode        →  Encode/Decode Base64, Hex, URL, Morse... │
│  /sysmon        →  Monitor de CPU, RAM, disco, processos    │
│  /cheatsheet    →  +80 comandos de referência interativos   │
│  /nmap          →  Scanner de rede com interface visual     │
│  /ipinfo        →  Geolocalização e info de IP              │
│  /password      →  Gerador de senhas seguras                │
│  /notepad       →  Bloco de notas com criptografia          │
│  /tunnels       →  Gerenciador Ngrok + Cloudflare Tunnel    │
│  /linux-manager →  Gerenciador de distros proot-distro      │
│  /kali-linux    →  Instalação e gerenciamento do Kali       │
│  /sudo          →  Interface PS.Sudo (Magisk/KernelSU)      │
│  /calculator    →  Calculadora                              │
│  /pentest       →  Ferramentas de pentest educativo         │
│  /thumbnails    →  Gerador de thumbnails                    │
└─────────────────────────────────────────────────────────────┘
```

---

## ┌─[ Instalação rápida ]

### Opção 1 — Script automático (recomendado)
```bash
# Clone o repositório
git clone https://github.com/PeekSecurity/ps.toolkit.git
cd ps.toolkit

# Execute o setup
bash setup.sh
```

### Opção 2 — Manual
```bash
# Atualizar Termux
pkg update && pkg upgrade -y

# Instalar dependências do sistema
pkg install python git wget curl whois dnsutils nmap -y

# Instalar dependências Python
pip install flask requests

# Rodar
python app.py
```

Abra o browser e acesse: **http://localhost:5000**

---

## ┌─[ Estrutura do projeto ]

```
ps.toolkit/
├── app.py              # Backend Flask — toda a lógica
├── setup.sh            # Script de instalação automática
├── ps.sudo             # Wrapper sudo para Termux (Magisk/KernelSU)
├── n26                 # Installer de túneis Ngrok/Cloudflare
├── static/
│   └── manifest.json   # PWA manifest (instalar como app)
└── README.md
```

---

## ┌─[ Instalar como PWA ]

O PS.Toolkit suporta instalação como app Android (PWA):

1. Abra `http://localhost:5000` no **Chrome**
2. Menu `⋮` → **"Adicionar à tela inicial"**
3. Pronto — ícone na home, abre em tela cheia

---

## ┌─[ Dependências ]

| Pacote | Tipo | Uso |
|--------|------|-----|
| `python` | Termux pkg | Runtime |
| `flask` | pip | Web framework |
| `requests` | pip | HTTP client |
| `git` | Termux pkg | Clone/update |
| `whois` | Termux pkg | Whois lookup |
| `dnsutils` | Termux pkg | dig / nslookup |
| `nmap` | Termux pkg | Port scanner |
| `wget` / `curl` | Termux pkg | Downloads |

> Tudo instalado automaticamente pelo `setup.sh`

---

## ┌─[ Aviso legal ]

```
╔══════════════════════════════════════════════════════════════╗
║  Este toolkit é desenvolvido para fins EDUCATIVOS.          ║
║  Use apenas em redes e sistemas que você possui ou tem      ║
║  autorização explícita para testar.                         ║
║                                                              ║
║  O uso indevido desta ferramenta é de responsabilidade      ║
║  exclusiva do usuário. Os desenvolvedores não se            ║
║  responsabilizam por qualquer uso ilegal ou antiético.      ║
╚══════════════════════════════════════════════════════════════╝
```

---

## ┌─[ Contribuindo ]

```bash
# Fork → Clone → Branch → Commit → Pull Request
git checkout -b feature/nova-ferramenta
git commit -m "feat: adiciona nova ferramenta X"
git push origin feature/nova-ferramenta
```

Sugestões, bugs e PRs são bem-vindos. Abra uma **issue** descrevendo.

---

## ┌─[ Créditos ]

```
┌─[peek@security:~]$ whoami
└─▶ PeekSecurity — construindo ferramentas para quem aprende hackeando
```

---

<div align="center">
<sub>// PS.TOOLKIT v2 — rootless · offline-first · educativo //</sub>
</div>
