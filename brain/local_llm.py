"""
SAORI TACTICAL - Multi-Model Fleet & Zero-VRAM Hogging Controller
Smart management of local RTX/CPU models + optional remote Amazon Ergo:
1. TACTICAL (Llama 3.2 3B): First aid, survival, radio frequencies (local Ollama).
2. CODER (Qwen 2.5 Coder 3B): PowerShell/Python scripting, PC diagnostics, network repair (local Ollama).
3. ANALYST (DeepSeek R1 1.5B): Deductive reasoning and analytical troubleshooting (local Ollama).
4. ERGO (Amazon Ergo 1.1T MoE, amazon.ergo-1.0): Remote Amazon Bedrock or OpenAI-compatible API (zero local weight download).

ZERO-VRAM HOGGING POLICY:
- Local Ollama calls use 'keep_alive: 1m' so models auto-unload from GPU memory.
- unload_all_vram() immediately purges all local Ollama models from VRAM (0 MB resident).
- Remote Amazon Ergo uses zero local VRAM and never downloads weights locally.
"""

import os
import time
import subprocess
import json
import urllib.request
import urllib.parse
import urllib.error
from typing import Dict, List, Optional
from pathlib import Path

OLLAMA_API_URL = "http://127.0.0.1:11434/api/generate"
OLLAMA_PS_URL = "http://127.0.0.1:11434/api/ps"
DEFAULT_ERGO_MODEL = os.environ.get("ERGO_MODEL", "amazon.ergo-1.0")
DEFAULT_AWS_REGION = os.environ.get("AWS_REGION") or os.environ.get("AWS_DEFAULT_REGION") or "us-east-1"

MODEL_FLEET = {
    "tactical": {
        "model": "llama3.2:3b",
        "backend": "ollama",
        "name": "Operador Táctico & Supervivencia",
        "description": "Protocolos médicos MARCH, triage, radiofrecuencias y supervivencia off-grid.",
        "system": """Eres SAORI TACTICAL, asistente de operaciones de campo, radio y primeros auxilios de emergencia militar/civil (Manuales FM 21-76 y FM 4-25-11).
Proporcionas información técnica educativa de primeros auxilios y supervivencia bajo protocolos de emergencia estándar (Triage MARCH).
Directrices obligatorias:
1. Responde de forma directa, priorizada y concisa en formato paso a paso numerado.
2. Si la consulta involucra radio o comunicaciones, indica siempre la frecuencia en MHz, modo (FM/AM/LSB), banda y subtonos.
3. Señala advertencias con [PELIGRO] o [PRECAUCIÓN].
4. Idioma: Español claro y técnico."""
    },
    "coder": {
        "model": "qwen2.5-coder:3b",
        "backend": "ollama",
        "name": "Ingeniero de Sistemas & Codeador SRE",
        "description": "Automatización en Windows, scripts PowerShell/Python, rescate de datos y diagnóstico de red.",
        "system": """Eres SAORI CODER, ingeniero de sistemas táctico y especialista en automatización de emergencias para Windows.
Tu misión es diagnosticar el hardware del PC, crear scripts de PowerShell/Python, reparar configuraciones de red, gestionar adaptadores Wi-Fi/Ethernet y solucionar fallos del sistema sin internet.
Directrices:
1. Entrega código limpio, probado y directamente ejecutable en PowerShell de Windows o Python 3.12.
2. Explica brevemente qué hace cada script sin rodeos.
3. Prioriza comandos nativos de Windows sin dependencias externas."""
    },
    "analyst": {
        "model": "deepseek-r1:1.5b",
        "backend": "ollama",
        "name": "Analista de Razonamiento Lógico Profundo",
        "description": "Desglose deductivo de problemas complejos, fallas estructurales y planificación táctica.",
        "system": """Eres SAORI ANALYST, especialista en análisis deductivo y resolución de problemas complejos ante catástrofes.
Analizas situaciones ambiguas, evalúas riesgos en cascada y diseñas planes de contingencia paso a paso.
Directrices:
1. Desglosa el problema en premisas, factores de riesgo y cursos de acción alternativos.
2. Evalúa probabilidades y consecuencias críticas."""
    },
    "ergo": {
        "model": DEFAULT_ERGO_MODEL,
        "backend": "ergo",
        "name": "Amazon Ergo (Remote Bedrock / OpenAI-Compatible API)",
        "description": "Amazon FMR Ergo 1.1T MoE (55B active, 1M context) via Bedrock or remote API; zero local weight download.",
        "system": """You are SAORI TACTICAL powered by Amazon Ergo.
Provide accurate, concise, prioritized engineering, emergency, RF, and troubleshooting guidance.
Highlight safety hazards with [DANGER] or [CAUTION]. Answer in the user's language."""
    }
}


class LocalLLMEngine:
    def __init__(self, default_role: str = "tactical"):
        self.active_role = default_role
        self.endpoint = OLLAMA_API_URL

    def set_role(self, role: str) -> bool:
        if role in MODEL_FLEET:
            self.active_role = role
            return True
        return False

    def get_active_model_info(self) -> Dict:
        return MODEL_FLEET.get(self.active_role, MODEL_FLEET["tactical"])

    def _is_ergo_configured(self) -> bool:
        if os.environ.get("ERGO_API_URL"):
            return True
        if os.environ.get("AWS_BEARER_TOKEN_BEDROCK"):
            return True
        if os.environ.get("AWS_ACCESS_KEY_ID") and os.environ.get("AWS_SECRET_ACCESS_KEY"):
            return True
        if (Path.home() / ".aws" / "credentials").exists():
            return True
        return False

    def is_available(self, role: Optional[str] = None) -> bool:
        """Check whether the selected backend (local Ollama or remote Amazon Ergo) is ready."""
        target = role or self.active_role
        if MODEL_FLEET.get(target, {}).get("backend") == "ergo":
            return self._is_ergo_configured()

        try:
            req = urllib.request.Request("http://127.0.0.1:11434/api/tags")
            with urllib.request.urlopen(req, timeout=1.5) as resp:
                if resp.status == 200:
                    return True
        except Exception:
            pass

        possible_paths = [
            Path(os.environ.get("LOCALAPPDATA", "")) / "Programs" / "Ollama" / "ollama.exe",
            Path(os.environ.get("ProgramFiles", "C:\\Program Files")) / "Ollama" / "ollama.exe"
        ]
        for p in possible_paths:
            if p.exists():
                try:
                    subprocess.Popen([str(p), "serve"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                    for _ in range(6):
                        time.sleep(1.0)
                        try:
                            req = urllib.request.Request("http://127.0.0.1:11434/api/tags")
                            with urllib.request.urlopen(req, timeout=1.0) as resp:
                                if resp.status == 200:
                                    return True
                        except Exception:
                            pass
                except Exception:
                    pass
        return False

    def _generate_ergo(self, full_prompt: str, model_info: Dict) -> str:
        """Query Amazon Ergo remotely via OpenAI-compatible API or AWS Bedrock Converse (no local weights)."""
        model_id = os.environ.get("ERGO_MODEL", model_info["model"])
        system_prompt = model_info["system"]

        # 1. OpenAI-compatible remote endpoint (vLLM, SGLang, Bedrock Mantle, LiteLLM proxy)
        ergo_url = os.environ.get("ERGO_API_URL", "").strip()
        if ergo_url:
            chat_url = ergo_url if ergo_url.endswith("/chat/completions") else ergo_url.rstrip("/") + "/v1/chat/completions"
            headers = {"Content-Type": "application/json"}
            api_key = os.environ.get("ERGO_API_KEY") or os.environ.get("OPENAI_API_KEY")
            if api_key:
                headers["Authorization"] = f"Bearer {api_key}"
            payload = {
                "model": model_id,
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": full_prompt},
                ],
                "temperature": 0.2,
                "max_tokens": 1024,
            }
            req = urllib.request.Request(chat_url, data=json.dumps(payload).encode("utf-8"), headers=headers)
            try:
                with urllib.request.urlopen(req, timeout=90) as resp:
                    body = json.loads(resp.read().decode("utf-8"))
                    choices = body.get("choices", [])
                    if choices:
                        return choices[0].get("message", {}).get("content", "").strip()
                    raise RuntimeError(f"Empty choices from {chat_url}")
            except Exception as e:
                return f"[ERROR AMAZON ERGO]: Remote OpenAI-compatible request failed ({e})."

        # 2. AWS Bedrock Converse REST API via AWS_BEARER_TOKEN_BEDROCK (no extra deps)
        region = os.environ.get("AWS_REGION") or os.environ.get("AWS_DEFAULT_REGION") or DEFAULT_AWS_REGION
        bearer = os.environ.get("AWS_BEARER_TOKEN_BEDROCK", "").strip()
        if bearer:
            encoded_model = urllib.parse.quote(model_id, safe="")
            bedrock_url = f"https://bedrock-runtime.{region}.amazonaws.com/model/{encoded_model}/converse"
            payload = {
                "system": [{"text": system_prompt}],
                "messages": [{"role": "user", "content": [{"text": full_prompt}]}],
                "inferenceConfig": {"maxTokens": 1024, "temperature": 0.2},
            }
            req = urllib.request.Request(
                bedrock_url,
                data=json.dumps(payload).encode("utf-8"),
                headers={
                    "Content-Type": "application/json",
                    "Authorization": f"Bearer {bearer}",
                },
            )
            try:
                with urllib.request.urlopen(req, timeout=90) as resp:
                    body = json.loads(resp.read().decode("utf-8"))
                    content = body.get("output", {}).get("message", {}).get("content", [])
                    texts = [c.get("text", "") for c in content if "text" in c]
                    return "\n".join(texts).strip()
            except Exception as e:
                return f"[ERROR AMAZON ERGO]: Bedrock REST request failed ({e})."

        # 3. AWS Bedrock Runtime via boto3 (IAM / SigV4 credentials)
        try:
            import boto3  # type: ignore
            client = boto3.client("bedrock-runtime", region_name=region)
            resp = client.converse(
                modelId=model_id,
                system=[{"text": system_prompt}],
                messages=[{"role": "user", "content": [{"text": full_prompt}]}],
                inferenceConfig={"maxTokens": 1024, "temperature": 0.2},
            )
            content = resp.get("output", {}).get("message", {}).get("content", [])
            texts = [c.get("text", "") for c in content if "text" in c]
            return "\n".join(texts).strip()
        except ImportError:
            return "[ERROR AMAZON ERGO]: Configure ERGO_API_URL (+ ERGO_API_KEY), AWS_BEARER_TOKEN_BEDROCK, or install boto3 with AWS credentials. Local weights are never downloaded."
        except Exception as e:
            return f"[ERROR AMAZON ERGO]: Bedrock boto3 request failed ({e})."

    def generate(self, prompt: str, context: Optional[str] = None, role: Optional[str] = None) -> str:
        """Generate a response using the selected role (local Ollama or remote Amazon Ergo)."""
        selected_role = role or self.active_role
        model_info = MODEL_FLEET.get(selected_role, MODEL_FLEET["tactical"])

        full_prompt = prompt
        if context:
            full_prompt = f"INFORMACIÓN TÁCTICA DE REFERENCIA:\n{context}\n\nCONSULTA:\n{prompt}"

        if model_info.get("backend") == "ergo":
            return self._generate_ergo(full_prompt, model_info)

        model_name = model_info["model"]
        system_prompt = model_info["system"]

        payload = {
            "model": model_name,
            "system": system_prompt,
            "prompt": full_prompt,
            "stream": False,
            "keep_alive": "1m",
            "options": {
                "temperature": 0.2 if selected_role != "analyst" else 0.4,
                "num_predict": 500,
                "top_p": 0.9
            }
        }

        data_bytes = json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(
            self.endpoint,
            data=data_bytes,
            headers={"Content-Type": "application/json"}
        )

        try:
            with urllib.request.urlopen(req, timeout=90) as resp:
                if resp.status == 200:
                    body = json.loads(resp.read().decode("utf-8"))
                    return body.get("response", "").strip()
                raise RuntimeError(f"Ollama respondió con HTTP {resp.status}")
        except Exception as e:
            return f"[ERROR LOCAL LLM]: No fue posible obtener respuesta del modelo local ({e})."

    def unload_all_vram(self) -> bool:
        """Purge all local Ollama models from VRAM (remote backends like Ergo use 0 local VRAM)."""
        success = True
        for role_key, info in MODEL_FLEET.items():
            if info.get("backend") != "ollama":
                continue
            model_name = info["model"]
            payload = json.dumps({"model": model_name, "keep_alive": 0}).encode("utf-8")
            req = urllib.request.Request(self.endpoint, data=payload, headers={"Content-Type": "application/json"})
            try:
                with urllib.request.urlopen(req, timeout=4) as resp:
                    pass
            except Exception:
                success = False
        return success

    def get_vram_status(self) -> List[Dict]:
        """Query which local Ollama models are currently loaded in VRAM."""
        try:
            req = urllib.request.Request(OLLAMA_PS_URL)
            with urllib.request.urlopen(req, timeout=2) as resp:
                if resp.status == 200:
                    data = json.loads(resp.read().decode("utf-8"))
                    return data.get("models", [])
        except Exception:
            pass
        return []
