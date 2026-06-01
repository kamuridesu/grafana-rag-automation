OLLAMA_CONTEXT_LENGTH=8192 ollama serve &

until ollama list > /dev/null 2>&1; do
  echo "Waiting for ollama to start..."
  sleep 1
done

[ $(ollama list | grep -c "qwen3.5:4b") -gt 0 ] || ollama pull qwen3.5:4b
