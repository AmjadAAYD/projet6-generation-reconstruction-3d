"""Ask a local vision-capable Qwen model for a qualitative render review."""
import argparse
import base64
import json
from pathlib import Path
from urllib.request import Request, urlopen


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("image", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--model", default="qwen3.5:9b")
    args = parser.parse_args()
    prompt = ("En français, examine cette planche de rendus d'un portrait antique en marbre issus d'un unique "
              "modèle 3DGS compact. En trois puces courtes, décris la cohérence de le portrait "
              "entre les vues et les défauts visibles. Si un détail est incertain, indique-le. "
              "N'invente aucune mesure.")
    payload = {
        "model": args.model, "stream": False, "think": False, "keep_alive": 0,
        "messages": [{"role": "user", "content": prompt,
                      "images": [base64.b64encode(args.image.read_bytes()).decode("ascii")]}],
        "options": {"num_ctx": 4096, "num_predict": 320, "temperature": 0}
    }
    request = Request("http://127.0.0.1:11434/api/chat",
                      data=json.dumps(payload).encode(), headers={"Content-Type": "application/json"})
    with urlopen(request, timeout=180) as response:
        result = json.load(response)
    assert result.get("done") and result["message"]["content"].strip()
    review = "\n".join(line.rstrip() for line in result["message"]["content"].strip().splitlines())
    args.output.write_text(f"# Relecture qualitative locale ({args.model})\n\n"
                           + review + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
