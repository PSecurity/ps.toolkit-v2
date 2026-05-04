#!/data/data/com.termux/files/usr/bin/bash
# ============================================================
#  PS.TOOLKIT v2 — Setup Script
#  by PeekSecurity
# ============================================================

# Cores
P='\033[0;35m'   # roxo
C='\033[0;36m'   # ciano
G='\033[0;32m'   # verde
R='\033[0;31m'   # vermelho
Y='\033[0;33m'   # amarelo
W='\033[1;37m'   # branco
N='\033[0m'      # reset

# ── Banner ──────────────────────────────────────────────────
clear
echo -e "${P}"
cat << 'EOF'
██████╗ ███████╗    ████████╗ ██████╗  ██████╗ ██╗     ██╗  ██╗██╗████████╗
██╔══██╗██╔════╝    ╚══██╔══╝██╔═══██╗██╔═══██╗██║     ██║ ██╔╝██║╚══██╔══╝
██████╔╝███████╗       ██║   ██║   ██║██║   ██║██║     █████╔╝ ██║   ██║
██╔═══╝ ╚════██║       ██║   ██║   ██║██║   ██║██║     ██╔═██╗ ██║   ██║
██║     ███████║       ██║   ╚██████╔╝╚██████╔╝███████╗██║  ██╗██║   ██║
╚═╝     ╚══════╝       ╚═╝    ╚═════╝  ╚═════╝ ╚══════╝╚═╝  ╚═╝╚═╝   ╚═╝
EOF
echo -e "${N}"
echo -e "${C}                         v2 — Setup Script — by PeekSecurity${N}"
echo -e "${P}──────────────────────────────────────────────────────────────${N}"
echo ""

# ── Funções auxiliares ───────────────────────────────────────
ok()   { echo -e "${G}  [✔] ${1}${N}"; }
info() { echo -e "${C}  [*] ${1}${N}"; }
warn() { echo -e "${Y}  [!] ${1}${N}"; }
fail() { echo -e "${R}  [✘] ${1}${N}"; }
step() { echo -e "\n${P}┌─[ ${W}${1}${P} ]${N}"; }

# ── Verifica ambiente Termux ─────────────────────────────────
step "Verificando ambiente"

if [ ! -d "/data/data/com.termux" ]; then
    fail "Este script deve ser executado no Termux (Android)."
    exit 1
fi
ok "Termux detectado"

# Verifica armazenamento
if [ ! -d "$HOME/storage" ]; then
    info "Solicitando permissão de armazenamento..."
    termux-setup-storage
    sleep 2
fi
ok "Armazenamento OK"

# ── Atualizar repositórios ───────────────────────────────────
step "Atualizando pacotes"
info "Rodando pkg update..."
pkg update -y > /dev/null 2>&1 && ok "Repositórios atualizados" || warn "Falha parcial no update (continuando...)"

# ── Instalar dependências do sistema ────────────────────────
step "Instalando dependências do sistema"

PKGS=(python git wget curl whois dnsutils nmap openssl-tool)

for pkg in "${PKGS[@]}"; do
    if pkg list-installed 2>/dev/null | grep -q "^${pkg}/"; then
        ok "${pkg} já instalado"
    else
        info "Instalando ${pkg}..."
        pkg install -y "$pkg" > /dev/null 2>&1
        if pkg list-installed 2>/dev/null | grep -q "^${pkg}/"; then
            ok "${pkg} instalado"
        else
            warn "${pkg} falhou — algumas funções podem não funcionar"
        fi
    fi
done

# ── Instalar dependências Python ─────────────────────────────
step "Instalando dependências Python"

PY_PKGS=(flask requests)

for lib in "${PY_PKGS[@]}"; do
    info "Instalando ${lib}..."
    pip install "$lib" -q 2>/dev/null
    if python -c "import ${lib//-/_}" > /dev/null 2>&1; then
        ok "${lib} OK"
    else
        warn "${lib} pode não ter instalado corretamente"
    fi
done

# ── Permissões dos scripts ───────────────────────────────────
step "Configurando permissões"

[ -f "ps.sudo" ]  && chmod +x ps.sudo  && ok "ps.sudo executável"
[ -f "n26" ]      && chmod +x n26      && ok "n26 executável"
[ -f "app.py" ]   && ok "app.py encontrado"

# ── Cria script de atalho ────────────────────────────────────
step "Criando atalho de inicialização"

SHORTCUT="$HOME/start-pstoolkit.sh"
INSTALL_DIR="$(pwd)"

cat > "$SHORTCUT" << SCRIPT
#!/data/data/com.termux/files/usr/bin/bash
cd "$INSTALL_DIR"
echo ""
echo -e "\033[0;35m  [*] Iniciando PS.Toolkit v2...\033[0m"
echo -e "\033[0;36m  [*] Acesse: http://localhost:5000\033[0m"
echo ""
python app.py
SCRIPT

chmod +x "$SHORTCUT"
ok "Atalho criado em: ~/start-pstoolkit.sh"

# ── Verifica instalação final ────────────────────────────────
step "Verificação final"

ERRORS=0

python -c "import flask" > /dev/null 2>&1   && ok "flask ✔" || { fail "flask ausente"; ERRORS=$((ERRORS+1)); }
python -c "import requests" > /dev/null 2>&1 && ok "requests ✔" || { fail "requests ausente"; ERRORS=$((ERRORS+1)); }
command -v nmap   > /dev/null 2>&1 && ok "nmap ✔"   || warn "nmap não encontrado (scanner pode falhar)"
command -v whois  > /dev/null 2>&1 && ok "whois ✔"  || warn "whois não encontrado (lookup pode falhar)"
command -v dig    > /dev/null 2>&1 && ok "dig ✔"    || warn "dig não encontrado (nslookup será usado)"
[ -f "app.py" ]                    && ok "app.py ✔" || { fail "app.py não encontrado no diretório atual!"; ERRORS=$((ERRORS+1)); }

# ── Resultado ────────────────────────────────────────────────
echo ""
echo -e "${P}──────────────────────────────────────────────────────────────${N}"

if [ "$ERRORS" -eq 0 ]; then
    echo -e "${G}"
    echo "  ╔══════════════════════════════════════════════╗"
    echo "  ║   SETUP CONCLUÍDO COM SUCESSO!               ║"
    echo "  ║                                              ║"
    echo "  ║   Para iniciar:                              ║"
    echo "  ║     python app.py                            ║"
    echo "  ║     — ou —                                   ║"
    echo "  ║     bash ~/start-pstoolkit.sh                ║"
    echo "  ║                                              ║"
    echo "  ║   Acesse no browser:                         ║"
    echo "  ║     http://localhost:5000                    ║"
    echo "  ╚══════════════════════════════════════════════╝"
    echo -e "${N}"
else
    echo -e "${Y}"
    echo "  ╔══════════════════════════════════════════════╗"
    echo "  ║   SETUP CONCLUÍDO COM AVISOS (${ERRORS} erro(s))      ║"
    echo "  ║                                              ║"
    echo "  ║   Verifique os itens marcados com [✘]        ║"
    echo "  ║   e tente instalar manualmente.              ║"
    echo "  ║                                              ║"
    echo "  ║   Para iniciar mesmo assim:                  ║"
    echo "  ║     python app.py                            ║"
    echo "  ╚══════════════════════════════════════════════╝"
    echo -e "${N}"
fi

echo -e "${P}  // PS.TOOLKIT v2 — rootless · offline-first · educativo //${N}"
echo ""
