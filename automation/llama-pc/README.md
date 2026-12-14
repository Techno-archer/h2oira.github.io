# H2O Llama PC — Local Llama + Meta WhatsApp Business Cloud API Bridge

## Components
1. wa_cloud_bridge.py: Receives official Meta WhatsApp Business Cloud API webhooks (GET verification + POST inbound messages), classifies intent via local Ollama/Llama (http://localhost:11434), forwards normalized JSON into Google Apps Script H2O_Response_Daemon.gs, and sends an immediate WhatsApp confirmation with Ref_ID and matched deck link.
2. pipeline_worker.py: Executes the 4-state prospect-to-client lifecycle (NEW_INTAKE -> SUMMIT_COMPLETED -> ROUND_2_ADVANCE -> CONTRACT_EXECUTED), splitting Gemini Live Record transcripts into Internal Target Reports (for H2O) and External Structured Minutes & Action Briefs (for participants).

## Quick Start on Llama PC
    export WA_VERIFY_TOKEN="h2o_platinum_ridge_verify_2026"
    export WA_ACCESS_TOKEN="<META_CLOUD_API_PERMANENT_TOKEN>"
    export WA_PHONE_NUMBER_ID="<META_PHONE_NUMBER_ID>"
    export OLLAMA_MODEL="llama3.1:8b"
    python3 automation/llama-pc/wa_cloud_bridge.py
