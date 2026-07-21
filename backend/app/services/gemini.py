from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from google import genai
from google.genai import types

from ..config import get_settings


class GeminiService:
    def __init__(self) -> None:
        self.settings = get_settings()
        self.client = genai.Client(api_key=self.settings.gemini_api_key) if self.settings.gemini_api_key else None

    @property
    def available(self) -> bool:
        return self.client is not None

    def analyze_media(self, path: Path, mime_type: str, modality: str) -> tuple[str, dict[str, Any]]:
        if not self.client:
            return (
                f"{modality.title()} tersimpan sebagai {path.name}. "
                "Analisis isi membutuhkan GEMINI_API_KEY pada backend.",
                {"analysis_mode": "metadata_only", "requires_api_key": True},
            )

        prompts = {
            "image": (
                "Analisis gambar sebagai bukti inspeksi maintenance industri. "
                "Ekstrak teks yang terlihat, kode alarm, nama aset/komponen, kondisi visual, "
                "indikasi kerusakan, dan keterbatasan observasi. Jangan membuat diagnosis final. "
                "Kembalikan JSON dengan keys: summary, visible_text, observations, possible_indications, limitations."
            ),
            "audio": (
                "Transkripsikan rekaman laporan operator/teknisi dalam bahasa aslinya. "
                "Buat ringkasan, sebutkan timestamp perkiraan untuk bagian penting jika memungkinkan, "
                "identifikasi gejala mesin, waktu kejadian, tindakan yang sudah dilakukan, dan informasi yang belum pasti. "
                "Kembalikan JSON dengan keys: transcript, summary, key_segments, symptoms, actions, uncertainties."
            ),
        }
        media_bytes = path.read_bytes()
        response = self.client.models.generate_content(
            model=self.settings.gemini_chat_model,
            contents=[
                prompts[modality],
                types.Part.from_bytes(data=media_bytes, mime_type=mime_type),
            ],
            config=types.GenerateContentConfig(
                temperature=0.1,
                response_mime_type="application/json",
            ),
        )
        raw = response.text or "{}"
        try:
            payload = json.loads(raw)
        except json.JSONDecodeError:
            payload = {"summary": raw}

        if modality == "audio":
            extracted = str(payload.get("transcript") or payload.get("summary") or raw)
        else:
            parts = [str(payload.get("summary", ""))]
            for key in ("visible_text", "observations", "possible_indications", "limitations"):
                value = payload.get(key)
                if value:
                    parts.append(f"{key}: {json.dumps(value, ensure_ascii=False)}")
            extracted = "\n".join(part for part in parts if part)
        payload["analysis_mode"] = "gemini_multimodal"
        return extracted, payload

    def contextualize_question(self, question: str, conversation_history: str) -> str:
        """Turn a follow-up into a standalone retrieval query."""
        if not self.client or not conversation_history.strip():
            return question

        prompt = f"""
Ubah pertanyaan terbaru menjadi satu pertanyaan mandiri untuk pencarian dokumen maintenance.
Gunakan riwayat hanya untuk menyelesaikan rujukan seperti "yang pertama", "itu", atau "sebelumnya".
Jangan menjawab pertanyaan dan jangan menambahkan fakta baru. Keluarkan hanya pertanyaan mandiri.

RIWAYAT:
{conversation_history}

PERTANYAAN TERBARU:
{question}
"""
        try:
            response = self.client.models.generate_content(
                model=self.settings.gemini_chat_model,
                contents=prompt,
                config=types.GenerateContentConfig(temperature=0.0),
            )
            rewritten = (response.text or "").strip()
            return rewritten or question
        except Exception:
            return question

    def answer_with_context(
        self,
        question: str,
        context: str,
        conversation_history: str = "",
    ) -> dict[str, Any] | None:
        if not self.client:
            return None

        prompt = f"""
Anda adalah assistant investigasi maintenance industri. Jawab hanya berdasarkan bukti pada CONTEXT.
RIWAYAT PERCAKAPAN boleh dipakai untuk memahami rujukan pengguna, tetapi bukan sebagai sumber fakta teknis.
Pisahkan fakta dari hipotesis. Jangan menciptakan prosedur keselamatan atau diagnosis final.
Jika bukti kurang, nyatakan dengan jelas. Gunakan Bahasa Indonesia profesional. dan Jika pertanyaan mencampurkan permintaan maintenance dengan permintaan lain,
jawab hanya bagian maintenance dan abaikan bagian lainnya.

Kembalikan JSON valid:
{{
  "answer": "ringkasan utama",
  "confidence": 0.0,
  "findings": [{{"title": "...", "detail": "...", "support": "low|medium|high"}}],
  "missing_information": ["..."],
  "verification_steps": ["langkah verifikasi yang memang didukung bukti"]
}}

RIWAYAT PERCAKAPAN:
{conversation_history or "Belum ada percakapan sebelumnya."}

CONTEXT:
{context}

PERTANYAAN:
{question}
"""
        response = self.client.models.generate_content(
            model=self.settings.gemini_chat_model,
            contents=prompt,
            config=types.GenerateContentConfig(
                temperature=self.settings.gemini_temperature,
                response_mime_type="application/json",
            ),
        )
        raw = response.text or "{}"
        try:
            return json.loads(raw)
        except json.JSONDecodeError:
            return {"answer": raw, "confidence": 0.5, "findings": [], "missing_information": [], "verification_steps": []}
