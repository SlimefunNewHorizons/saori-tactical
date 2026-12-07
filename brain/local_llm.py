"""
SAORI TACTICAL - Multi-Model Fleet & Zero-VRAM Hogging Controller
Local model fleet management:
1. TACTICAL (Llama 3.2 3B): First aid, survival, radio frequencies (local Ollama).
2. CODER (Qwen 2.5 Coder 3B): PowerShell/Python scripting, PC diagnostics, network repair (local Ollama).
3. ANALYST (DeepSeek R1 1.5B): Deductive reasoning and analytical troubleshooting (local Ollama).
4. ERGO (Amazon FMR Ergo 1.1T MoE, 55B active, 1M context): Local vLLM / SGLang / llama.cpp (127.0.0.1:8000) or local Ollama across 3 official weight tiers:
   - ergo-mxfp4 : Amazon-FMR/Ergo       (~626 GB, MXFP4 4-bit)
   - ergo-mxfp8 : Amazon-FMR/Ergo-mxfp8 (~1.17 TB, MXFP8 8-bit)
   - ergo-bf16  : Amazon-FMR/Ergo-bf16  (~2.22 TB, BF16 16-bit)
   (Plus optional ERGO_API_URL / Bedrock fallback; weights are NEVER auto-downloaded.)

ZERO-VRAM HOGGING POLICY:
- Local Ollama calls use 'keep_alive: 1m' so models auto-unload from GPU memory.
- unload_all_vram() immediately purges all local Ollama models from VRAM (0 MB resident).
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
OLLAMA_TAGS_URL = "http://127.0.0.1:11434/api/tags"
DEFAULT_ERGO_LOCAL_URL = os.environ.get("ERGO_LOCAL_URL", "http://127.0.0.1:8000")
DEFAULT_AWS_REGION = os.environ.get("AWS_REGION") or os.environ.get("AWS_DEFAULT_REGION") or "us-east-1"

ERGO_SYSTEM_PROMPT = """You are SAORI TACTICAL powered by Amazon Ergo.
Provide accurate, concise, prioritized engineering, emergency, RF, and troubleshooting guidance.
Highlight safety hazards with [DANGER] or [CAUTION]. Answer in the user's language."""

ERGO_TIERS = {
    "ergo-mxfp4": {
        "model": "Amazon-FMR/Ergo",
        "size": "~626 GB",
        "quant": "MXFP4 (4-bit)",
        "bedrock_id": "amazon.ergo-1.0",
    },
    "ergo-mxfp8": {
        "model": "Amazon-FMR/Ergo-mxfp8",
        "size": "~1.17 TB",
        "quant": "MXFP8 (8-bit)",
        "bedrock_id": "amazon.ergo-1.0",
    },
    "ergo-bf16": {
        "model": "Amazon-FMR/Ergo-bf16",
        "size": "~2.22 TB",
        "quant": "BF16 (16-bit)",
        "bedrock_id": "amazon.ergo-1.0",
    },
}

MODEL_FLEET = {
    "tactical": {
        "model": "llama3.2:3b",
        "backend": "ollama",
        "name": "Operador Tactico & Supervivencia",
        "description": "Protocolos medicos MARCH, triage, radiofrecuencias y supervivencia off-grid.",
        "system": """Eres SAORI TACTICAL, asistente de operaciones de campo, radio y primeros auxilios de emergencia militar/civil (Manuales FM 21-76 y FM 4-25-11).
Proporcionas informacion tecnica educativa de primeros auxilios y supervivencia bajo protocolos de emergencia estandar (Triage MARCH).
Directrices obligatorias:
1. Responde de forma directa, priorizada y concisa en formato paso a paso numerado.
2. Si la consulta involucra radio o comunicaciones, indica siempre la frecuencia en MHz, modo (FM/AM/LSB), banda y subtonos.
3. Senala advertencias con [PELIGRO] o [PRECAUCION].
4. Idioma: Espanol claro y tecnico."""
    },
    "coder": {
        "model": "qwen2.5-coder:3b",
        "backend": "ollama",
        "name": "Ingeniero de Sistemas & Codeador SRE",
        "description": "Automatizacion en Windows, scripts PowerShell/Python, rescate de datos y diagnostico de red.",
        "system": """Eres SAORI CODER, ingeniero de sistemas tactico y especialista en automatizacion de emergencias para Windows.
Tu mision es diagnosticar el hardware del PC, crear scripts de PowerShell/Python, reparar configuraciones de red, gestionar adaptadores Wi-Fi/Ethernet y solucionar fallos del sistema sin internet.
Directrices:
1. Entrega codigo limpio, probado y directamente ejecutable en PowerShell de Windows o Python 3.12.
2. Explica brevemente que hace cada script sin rodeos.
3. Prioriza comandos nativos de Windows sin dependencias externas."""
    },
    "analyst": {
        "model": "deepseek-r1:1.5b",
        "backend": "ollama",
        "name": "Analista de Razonamiento Logico Profundo",
        "description": "Desglose deductivo de problemas complejos, fallas estructurales y planificacion tactica.",
        "system": """Eres SAORI ANALYST, especialista en analisis deductivo y resolucion de problemas complejos ante catastrofes.
Analizas situaciones ambiguas, evaluas riesgos en cascada y diseñas planes de contingencia paso a paso.
Directrices:
1. Desglosa el problema en premisas, factores de riesgo y cursos de accion alternativos.
2. Evalua probabilidades y consecuencias criticas."""
    },
    "ergo-mxfp4": {
        "model": ERGO_TIERS["ergo-mxfp4"]["model"],
        "backend": "ergo",
        "tier": "ergo-mxfp4",
        "name": "Amazon Ergo MXFP4 (~626 GB)",
        "description": "Local vLLM/SGLang/llama.cpp or Ollama: Amazon-FMR/Ergo (1.1T MoE, 55B active, 4-bit MXFP4, ~626 GB). Never auto-downloaded.",
        "system": ERGO_SYSTEM_PROMPT,
    },
    "ergo-mxfp8": {
        "model": ERGO_TIERS["ergo-mxfp8"]["model"],
        "backend": "ergo",
        "tier": "ergo-mxfp8",
        "name": "Amazon Ergo MXFP8 (~1.17 TB)",
        "description": "Local vLLM/SGLang/llama.cpp or Ollama: Amazon-FMR/Ergo-mxfp8 (1.1T MoE, 55B active, 8-bit MXFP8, ~1.17 TB). Never auto-downloaded.",
        "system": ERGO_SYSTEM_PROMPT,
    },
    "ergo-bf16": {
        "model": ERGO_TIERS["ergo-bf16"]["model"],
        "backend": "ergo",
        "tier": "ergo-bf16",
        "name": "Amazon Ergo BF16 (~2.22 TB)",
        "description": "Local vLLM/SGLang/llama.cpp or Ollama: Amazon-FMR/Ergo-bf16 (1.1T MoE, 55B active, BF16, ~2.22 TB). Never auto-downloaded.",
        "system": ERGO_SYSTEM_PROMPT,
    },
    "ergo": {
        "model": ERGO_TIERS[os.environ.get("ERGO_TIER", "ergo-mxfp4")]["model"] if os.environ.get("ERGO_TIER", "ergo-mxfp4") in ERGO_TIERS else ERGO_TIERS["ergo-mxfp4"]["model"],
        "backend": "ergo",
        "tier": os.environ.get("ERGO_TIER", "ergo-mxfp4") if os.environ.get("ERGO_TIER", "ergo-mxfp4") in ERGO_TIERS else "ergo-mxfp4",
        "name": "Amazon Ergo (Default MXFP4 ~626 GB)",
        "description": "Alias for ERGO_TIER (ergo-mxfp4 ~626 GB / ergo-mxfp8 ~1.17 TB / ergo-bf16 ~2.22 TB) via local vLLM/SGLang/Ollama or optional remote API.",
        "system": ERGO_SYSTEM_PROMPT,
    },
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

    def _local_ergo_url(self) -> str:
        return os.environ.get("ERGO_LOCAL_URL", DEFAULT_ERGO_LOCAL_URL).strip().rstrip("/")

    def _probe_local_ergo_server(self) -> bool:
        base = self._local_ergo_url()
        try:
            req = urllib.request.Request(f"{base}/v1/models")
            with urllib.request.urlopen(req, timeout=1.5) as resp:
                return resp.status == 200
        except Exception:
            return False

    def _probe_ollama_ergo_model(self, model_name: str) -> bool:
        try:
            req = urllib.request.Request(OLLAMA_TAGS_URL)
            with urllib.request.urlopen(req, timeout=1.5) as resp:
                if resp.status == 200:
                    data = json.loads(resp.read().decode("utf-8"))
                    names = {m.get("name", "").lower() for m in data.get("models", [])}
                    target = model_name.lower()
                    return any(target in n or "ergo" in n for n in names)
        except Exception:
            pass
        return False

    def _is_ergo_available(self, model_info: Dict) -> bool:
        if self._probe_local_ergo_server():
            return True
        if self._probe_ollama_ergo_model(os.environ.get("ERGO_MODEL", model_info["model"])):
            return True
        if os.environ.get("ERGO_API_URL") or os.environ.get("AWS_BEARER_TOKEN_BEDROCK"):
            return True
        if os.environ.get("AWS_ACCESS_KEY_ID") and os.environ.get("AWS_SECRET_ACCESS_KEY"):
            return True
        if (Path.home() / ".aws" / "credentials").exists():
            return True
        return False

    def is_available(self, role: Optional[str] = None) -> bool:
        """Check whether the selected backend (local Ollama or local/remote Amazon Ergo) is ready."""
        target = role or self.active_role
        info = MODEL_FLEET.get(target, MODEL_FLEET["tactical"])
        if info.get("backend") == "ergo":
            return self._is_ergo_available(info)

        try:
            req = urllib.request.Request(OLLAMA_TAGS_URL)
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
                            req = urllib.request.Request(OLLAMA_TAGS_URL)
                            with urllib.request.urlopen(req, timeout=1.0) as resp:
                                if resp.status == 200:
                                    return True
                        except Exception:
                            pass
                except Exception:
                    pass
        return False

    def _call_openai_chat(self, base_or_chat_url: str, model_id: str, system_prompt: str, full_prompt: str, api_key: Optional[str] = None) -> str:
        chat_url = base_or_chat_url if base_or_chat_url.endswith("/chat/completions") else base_or_chat_url.rstrip("/") + "/v1/chat/completions"
        headers = {"Content-Type": "application/json"}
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
        with urllib.request.urlopen(req, timeout=120) as resp:
            body = json.loads(resp.read().decode("utf-8"))
            choices = body.get("choices", [])
            if choices:
                return choices[0].get("message", {}).get("content", "").strip()
            raise RuntimeError(f"Empty choices from {chat_url}")

    def _generate_ergo(self, full_prompt: str, model_info: Dict) -> str:
        """Query Amazon Ergo via local vLLM/SGLang/llama.cpp/Ollama first, or optional remote API."""
        model_id = os.environ.get("ERGO_MODEL", model_info["model"])
        system_prompt = model_info["system"]

        # 1. Local OpenAI-compatible runtime (vLLM / SGLang / llama.cpp on 127.0.0.1:8000 or ERGO_LOCAL_URL)
        if self._probe_local_ergo_server():
            try:
                return self._call_openai_chat(self._local_ergo_url(), model_id, system_prompt, full_prompt)
            except Exception as e:
                return f"[ERROR LOCAL ERGO]: Local OpenAI-compatible server failed ({e})."

        # 2. Local Ollama if user pre-registered an Ergo GGUF/custom tag (never auto-pulled)
        if self._probe_ollama_ergo_model(model_id):
            return self._generate_ollama(model_id, system_prompt, full_prompt, temp=0.2)

        # 3. Optional remote OpenAI-compatible endpoint (ERGO_API_URL)
        ergo_url = os.environ.get("ERGO_API_URL", "").strip()
        if ergo_url:
            api_key = os.environ.get("ERGO_API_KEY") or os.environ.get("OPENAI_API_KEY")
            try:
                return self._call_openai_chat(ergo_url, model_id, system_prompt, full_prompt, api_key=api_key)
            except Exception as e:
                return f"[ERROR AMAZON ERGO]: Remote endpoint failed ({e})."

        # 4. Optional AWS Bedrock Converse REST API via AWS_BEARER_TOKEN_BEDROCK
        tier_key = model_info.get("tier", "ergo-mxfp4")
        bedrock_id = os.environ.get("ERGO_BEDROCK_MODEL", ERGO_TIERS.get(tier_key, {}).get("bedrock_id", "amazon.ergo-1.0"))
        region = os.environ.get("AWS_REGION") or os.environ.get("AWS_DEFAULT_REGION") or DEFAULT_AWS_REGION
        bearer = os.environ.get("AWS_BEARER_TOKEN_BEDROCK", "").strip()
        if bearer:
            encoded_model = urllib.parse.quote(bedrock_id, safe="")
            bedrock_url = f"https://bedrock-runtime.{region}.amazonaws.com/model/{encoded_model}/converse"
            payload = {
                "system": [{"text": system_prompt}],
                "messages": [{"role": "user", "content": [{"text": full_prompt}]}],
                "inferenceConfig": {"maxTokens": 1024, "temperature": 0.2},
            }
            req = urllib.request.Request(
                bedrock_url,
                data=json.dumps(payload).encode("utf-8"),
                headers={"Content-Type": "application/json", "Authorization": f"Bearer {bearer}"},
            )
            try:
                with urllib.request.urlopen(req, timeout=120) as resp:
                    body = json.loads(resp.read().decode("utf-8"))
                    content = body.get("output", {}).get("message", {}).get("content", [])
                    return "\n".join(c.get("text", "") for c in content if "text" in c).strip()
            except Exception as e:
                return f"[ERROR AMAZON ERGO]: Bedrock REST failed ({e})."

        return (
            f"[ERGO NOT RUNNING]: Selected tier '{tier_key}' ({model_id}). "
            "Start local vLLM/SGLang/llama.cpp on http://127.0.0.1:8000 (or set ERGO_LOCAL_URL), "
            "register an Ergo model in local Ollama, or set ERGO_API_URL / AWS_BEARER_TOKEN_BEDROCK."
        )

    def _generate_ollama(self, model_name: str, system_prompt: str, full_prompt: str, temp: float = 0.2) -> str:
        payload = {
            "model": model_name,
            "system": system_prompt,
            "prompt": full_prompt,
            "stream": False,
            "keep_alive": "1m",
            "options": {"temperature": temp, "num_predict": 500, "top_p": 0.9},
        }
        req = urllib.request.Request(
            self.endpoint,
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
        )
        try:
            with urllib.request.urlopen(req, timeout=90) as resp:
                if resp.status == 200:
                    body = json.loads(resp.read().decode("utf-8"))
                    return body.get("response", "").strip()
                raise RuntimeError(f"Ollama HTTP {resp.status}")
        except Exception as e:
            return f"[ERROR LOCAL LLM]: No fue posible obtener respuesta del modelo local ({e})."

    def generate(self, prompt: str, context: Optional[str] = None, role: Optional[str] = None) -> str:
        """Generate a response using the selected role (local Ollama or local/remote Amazon Ergo)."""
        selected_role = role or self.active_role
        model_info = MODEL_FLEET.get(selected_role, MODEL_FLEET["tactical"])

        full_prompt = prompt
        if context:
            full_prompt = f"INFORMACION TACTICA DE REFERENCIA:\n{context}\n\nCONSULTA:\n{prompt}"

        if model_info.get("backend") == "ergo":
            return self._generate_ergo(full_prompt, model_info)

        temp = 0.2 if selected_role != "analyst" else 0.4
        return self._generate_ollama(model_info["model"], model_info["system"], full_prompt, temp=temp)

    def unload_all_vram(self) -> bool:
        """Purge all local Ollama models from VRAM (0 MB resident)."""
        success = True
        for role_key, info in MODEL_FLEET.items():
            if info.get("backend") != "ollama":
                continue
            payload = json.dumps({"model": info["model"], "keep_alive": 0}).encode("utf-8")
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
