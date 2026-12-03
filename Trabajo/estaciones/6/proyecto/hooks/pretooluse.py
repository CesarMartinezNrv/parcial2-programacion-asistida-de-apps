"""Valida eventos por stdin; no ejecuta sus comandos."""
import json
import re
import sys

sys.stderr.reconfigure(encoding="utf-8")

def bloquear(motivo):
    print(motivo, file=sys.stderr)
    sys.exit(2)

try:
    evento = json.load(sys.stdin)
    entrada = evento.get("entrada", evento.get("tool_input", {}))
    if not isinstance(entrada, dict):
        bloquear("Evento inválido")
except (ValueError, AttributeError):
    bloquear("Evento inválido")

texto = " ".join(str(v) for v in entrada.values()).replace("\\", "/")
secreto = r"(?<![\w.-])\.env(?!\.example(?![\w.-]))(?![\w-])"
if re.search(secreto, texto, re.I):
    bloquear("Archivo de secretos protegido")

comando = str(entrada.get("comando", entrada.get("command", "")))
if re.search(r"(?:^|[;&|\n])\s*(?:sudo\s+)?(?:rm|rmdir|rd|Remove-Item)\b", comando, re.I):
    if re.search(r"(?:-[\w]*r[\w]*|--recursive|/s|-Recurse)\b", comando, re.I):
        bloquear("Borrado recursivo requiere revisión")
red = r"\b(?:curl|wget|Invoke-WebRequest|Invoke-RestMethod|iwr|irm)\b"
interprete = r"\|\s*(?:&\s*)?(?:ba|da|z|k)?sh\b|\|\s*(?:iex|Invoke-Expression|python|pwsh|powershell)\b"
if re.search(red, comando, re.I) and re.search(interprete, comando, re.I):
    bloquear("Ejecución directa de contenido remoto")
sys.exit(0)
