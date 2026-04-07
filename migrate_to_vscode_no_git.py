#!/usr/bin/env python3
"""
Migração automática: Antigravity → VS Code + Continue + Qwen
VERSÃO SEM GIT - usa shutil para backup
"""
import json
import os
import shutil
import sys
from datetime import datetime
from pathlib import Path

class Migrator:
    def __init__(self, dry_run: bool = False):
        self.dry_run = dry_run
        self.root = Path.cwd()
        self.backup = self.root / f".backup_mig_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        self.created = []

    def log(self, msg: str):
        print(f"[{'DRY-RUN' if self.dry_run else 'MIG'}] {msg}")

    def backup_if_exists(self, path: Path):
        """Backup usando shutil (sem Git)"""
        if path.exists():
            dest = self.backup / path.relative_to(self.root)
            dest.parent.mkdir(parents=True, exist_ok=True)
            if not self.dry_run:
                if path.is_dir():
                    shutil.copytree(path, dest, dirs_exist_ok=True)
                else:
                    shutil.copy2(path, dest)
            self.log(f"Backup de {path}")

    def write(self, path: Path, content: str | dict):
        if isinstance(content, dict):
            content = json.dumps(content, indent=2, ensure_ascii=False)
        path.parent.mkdir(parents=True, exist_ok=True)
        if not self.dry_run:
            path.write_text(content, encoding="utf-8")
        self.created.append(str(path.relative_to(self.root)))
        self.log(f"Gerado: {path.relative_to(self.root)}")

    def run(self):
        self.log("🚀 Iniciando migração Antigravity → VS Code + Continue + Qwen")
        self.log("⚠️ Modo SEM GIT - backup via shutil")
        
        # 1. VS Code Configs
        self.setup_vscode()
        # 2. Continue Config
        self.setup_continue()
        # 3. Contexto Quantitativo
        self.setup_context()
        # 4. Ambiente Python
        self.setup_venv()
        # 5. Validação
        self.validate()
        
        self.print_summary()

    def setup_vscode(self):
        self.backup_if_exists(self.root / ".vscode")
        
        self.write(self.root / ".vscode" / "extensions.json", {
            "recommendations": [
                "ms-python.python",
                "ms-python.vscode-pylance",
                "charliermarsh.ruff",
                "ms-python.mypy-type-checker",
                "continue.continue",
                "ms-toolsai.jupyter"
            ]
        })

        self.write(self.root / ".vscode" / "settings.json", {
            "python.defaultInterpreterPath": ".venv\\Scripts\\python.exe",
            "python.testing.pytestEnabled": True,
            "python.testing.pytestArgs": ["tests/", "--asyncio-mode=auto"],
            "ruff.enable": True,
            "ruff.format.enabled": True,
            "mypy-type-checker.args": ["--strict", "--ignore-missing-imports"],
            "editor.formatOnSave": True,
            "editor.codeActionsOnSave": {"source.fixAll.ruff": "explicit"},
            "continue.showWelcomeTextOnStartup": False
        })

        self.write(self.root / ".vscode" / "launch.json", {
            "version": "0.2.0",
            "configurations": [
                {
                    "name": "Python: Async Debug",
                    "type": "debugpy",
                    "request": "launch",
                    "program": "${file}",
                    "console": "integratedTerminal",
                    "justMyCode": True
                },
                {
                    "name": "Pytest: Run Current",
                    "type": "debugpy",
                    "request": "launch",
                    "module": "pytest",
                    "args": ["${relativeFile}", "-v", "--asyncio-mode=auto", "-s"],
                    "console": "integratedTerminal"
                }
            ]
        })

    def setup_continue(self):
        self.backup_if_exists(self.root / ".continue")
        self.write(self.root / ".continue" / "config.json", {
            "models": [
                {
                    "title": "Qwen 2.5 Coder 32B",
                    "provider": "openai",
                    "model": "qwen2.5-coder-32b-instruct",
                    "apiBase": "https://api.openrouter.ai/v1",
                    "apiKey": "${OPENROUTER_API_KEY}",
                    "contextLength": 131072
                }
            ],
            "customCommands": [
                {
                    "name": "Revisar Módulo GEX",
                    "prompt": "Analise este módulo de Gamma Exposure. Verifique: 1) Cálculo correto de Greeks (Black-Scholes) 2) Sinal (+/-) por tipo 3) Agregação por strike 4) Tratamento de 0DTE e OI mínimo 5) Performance async."
                },
                {
                    "name": "Gerar Testes Assíncronos",
                    "prompt": "Crie testes pytest para esta função. Cubra: casos normais, bordas (OI=0, DTE=0, IV>3), mocks da tastytrade API, validação Pydantic, e execução assíncrona."
                }
            ],
            "contextProviders": ["codebase", "files", "docs", "diff", "terminal"],
            "rules": [
                "Use Decimal para preços/strikes, float apenas para Greeks/IV",
                "Sempre validar ordens com dry_run=True antes de execução real",
                "Isole cálculos financeiros em funções puras (sem side effects)",
                "Use pydantic-settings para configuração e validação"
            ]
        })

    def setup_context(self):
        self.backup_if_exists(self.root / "AGENT_CONTEXT.md")
        self.backup_if_exists(self.root / "CODING_STANDARDS.md")
        self.backup_if_exists(self.root / "MATH_REFERENCE.md")

        self.write(self.root / "AGENT_CONTEXT.md", """# 🤖 Contexto do Agente - GEX Dashboard (Opções)
## Objetivo
Construir um pipeline para coleta, cálculo e visualização de Gamma Exposure (GEX) via tastytrade API.

## Stack
- Python 3.11+, `tastytrade>=12.3.2` (tastyware), `mibian`, `plotly`
- Async-native, Pydantic para contratos de dados, pytest-asyncio para testes

## Fluxo
1. Obter chain de opções → 2. Calcular IV & Greeks (Black-Scholes) → 3. Agregar GEX por strike → 4. Identificar níveis-chave → 5. Exibir regime

## Regras de Segurança
- 🔐 Sandbox por padrão
- 🔐 dry_run=True obrigatório
- ⚡ Cache de 5min para Greeks
- 📏 Filtrar OI < 50 e strikes fora de ±10% do spot
""")

        self.write(self.root / "CODING_STANDARDS.md", """# 📐 Padrões de Código
- ✅ Type hints em TODOS os parâmetros e retornos
- ✅ `pydantic` para models, `pydantic-settings` para config
- ✅ `async/await` para I/O
- ✅ Logging estruturado
- ✅ Testes: `pytest`, `pytest-asyncio`
- ✅ Lint/Format: `ruff`, `mypy --strict`
- ✅ Sem `print()` em produção
""")

        self.write(self.root / "MATH_REFERENCE.md", """# 📐 Referências Matemáticas (GEX/Opções)
## Black-Scholes Greeks
- `Gamma`: ∂²V/∂S² (aceleração do delta)
- `Delta`: ∂V/∂S (sensibilidade ao subjacente)

## GEX
`GEX = Σ(Gamma × OI × 100 × Preço_Subjacente × Sinal)`
- Calls: `+1`, Puts: `-1`

## Níveis-Chave
- `Gamma Flip`: Strike onde GEX acumulado cruza zero
- `Call Wall`: Maior concentração de call GEX
- `Put Wall`: Maior concentração de put GEX
""")

    def setup_venv(self):
        venv = self.root / ".venv"
        if not self.dry_run:
            if not venv.exists():
                self.log("Criando ambiente virtual...")
                subprocess.run([sys.executable, "-m", "venv", ".venv"], check=True)
            
            python = str(venv / "Scripts" / "python.exe")
            self.log("Instalando dependências...")
            subprocess.run([python, "-m", "pip", "install", "-U", "pip"], check=True, stdout=subprocess.DEVNULL)
            
            reqs = """tastytrade>=12.3.2
mibian
scipy
pydantic>=2.6
pydantic-settings>=2.2
plotly>=5.18
ruff>=0.3
mypy>=1.8
pytest>=8.0
pytest-asyncio>=0.23
httpx>=0.27
python-dotenv>=1.0
"""
            req_path = self.root / "requirements.txt"
            if not req_path.exists():
                self.write(req_path, reqs)
            subprocess.run([python, "-m", "pip", "install", "-r", str(req_path)], check=True)

    def validate(self):
        self.log("Validando instalação...")
        try:
            python = str(self.root / ".venv\\Scripts\\python.exe")
            result = subprocess.run([python, "-c", "import tastytrade; import pydantic; print('✅ Deps OK')"], 
                                  capture_output=True, text=True, check=True)
            self.log(result.stdout.strip())
        except Exception as e:
            self.log(f"⚠️ Validação falhou: {e}")

    def print_summary(self):
        print("\n" + "="*60)
        print("✅ MIGRAÇÃO CONCLUÍDA")
        print("="*60)
        print(f"📁 Arquivos gerados: {len(self.created)}")
        for f in self.created:
            print(f"   • {f}")
        print("\n🔧 PRÓXIMOS PASSOS:")
        print("1. Abra a pasta no VS Code: `code .`")
        print("2. Instale as extensões recomendadas")
        print("3. Configure API Key: `code .continue/config.json`")
        print("4. Ative o ambiente: `.venv\\Scripts\\activate`")
        print("5. Rode: `pytest tests/ -v --asyncio-mode=auto`")
        if self.backup.exists():
            print(f"\n📦 Backup salvo em: {self.backup}")
        print("="*60)


if __name__ == "__main__":
    import subprocess  # Import aqui para evitar erro se não tiver Git
    dry = "--dry-run" in sys.argv
    Migrator(dry_run=dry).run()