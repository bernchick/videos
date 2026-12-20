from __future__ import annotations

import argparse
import json
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Literal

TARGET_SECONDS = 84
VALID_STATUSES = ("pendente", "gerando", "aprovado", "sem_cota")
Status = Literal["pendente", "gerando", "aprovado", "sem_cota"]


@dataclass
class Shot:
    shot_id: str
    block: str
    duration_s: int
    camera: str
    dialogue: str
    prompt_9_16: str
    status: Status = "pendente"
    output_file: str = ""


DEFAULT_SHOTS: list[Shot] = [
    Shot(
        shot_id='S01',
        block='retorno',
        duration_s=8,
        camera='Push-in lento no capô brilhando',
        dialogue="Boca Abertinha: 'Olha isso, Bernardinho! Tá pronto pra tudo.'",
        prompt_9_16=(
            'Vertical 9:16 Pixar-style 3D animation, cinematic, same cozy mechanic workshop, a polished colorful classic car, no logos or brand names anywhere, only ONE of each character, no duplicates. Characters: Boca Abertinha (young guy, messy beachy brown hair, white tank top, purple shorts, plain sneakers, always with a microfiber cloth); Bernardinho (tiny chubby yellow chick mechanic, red cap backwards, blue overalls); Neném (small scruffy caramel mutt dog, floppy ear); Cara de Pato (thin rival man, slicked hair, long nose, crooked smirk, no glasses, black jacket). Dialogue in Brazilian Portuguese. Warm morning sun through the steel garage door hits the shiny hood. Boca Abertinha rests the cloth on his shoulder, admires the car and calls out proudly: "Olha isso, Bernardinho! Tá pronto pra tudo."'
        ),
    ),
    Shot(
        shot_id='S02',
        block='retorno',
        duration_s=8,
        camera='Plano médio na bancada',
        dialogue="Bernardinho: 'Pronto pra tudo... menos pra conta, né, Boca Abertinha? Né, Neném?'",
        prompt_9_16=(
            'Vertical 9:16 Pixar-style 3D animation, cinematic, same cozy mechanic workshop, a polished colorful classic car, no logos or brand names anywhere, only ONE of each character, no duplicates. Characters: Boca Abertinha (young guy, messy beachy brown hair, white tank top, purple shorts, plain sneakers, always with a microfiber cloth); Bernardinho (tiny chubby yellow chick mechanic, red cap backwards, blue overalls); Neném (small scruffy caramel mutt dog, floppy ear); Cara de Pato (thin rival man, slicked hair, long nose, crooked smirk, no glasses, black jacket). Dialogue in Brazilian Portuguese. At the workbench Bernardinho lifts an oversized wrench and raises an eyebrow, then looks at the dog; Neném wags his tail on a parts crate and barks once. Bernardinho: "Pronto pra tudo... menos pra conta, né, Boca Abertinha? Né, Neném?"'
        ),
    ),
    Shot(
        shot_id='S03',
        block='provocação',
        duration_s=10,
        camera='Contra-plongée na porta',
        dialogue="Cara de Pato: 'E aí, Bernardinho? Achei que já tinham fechado as portas...' Boca: 'Cara de Pato... o que cê quer aqui?'",
        prompt_9_16=(
            'Vertical 9:16 Pixar-style 3D animation, cinematic, same cozy mechanic workshop, a polished colorful classic car, no logos or brand names anywhere, only ONE of each character, no duplicates. Characters: Boca Abertinha (young guy, messy beachy brown hair, white tank top, purple shorts, plain sneakers, always with a microfiber cloth); Bernardinho (tiny chubby yellow chick mechanic, red cap backwards, blue overalls); Neném (small scruffy caramel mutt dog, floppy ear); Cara de Pato (thin rival man, slicked hair, long nose, crooked smirk, no glasses, black jacket). Dialogue in Brazilian Portuguese. Low-angle shot: the garage door creaks open and Cara de Pato leans on the frame with a crooked smirk; Neném growls softly. Cara de Pato: "E aí, Bernardinho? Achei que vocês já tinham fechado as portas..." Boca Abertinha, annoyed: "Cara de Pato... o que cê quer aqui?"'
        ),
    ),
    Shot(
        shot_id='S04',
        block='provocação',
        duration_s=10,
        camera='Câmera acompanha ele em volta do carro',
        dialogue="Cara de Pato: 'Boca Abertinha, essa lata não faz zero a cem nem empurrada.'",
        prompt_9_16=(
            'Vertical 9:16 Pixar-style 3D animation, cinematic, same cozy mechanic workshop, a polished colorful classic car, no logos or brand names anywhere, only ONE of each character, no duplicates. Characters: Boca Abertinha (young guy, messy beachy brown hair, white tank top, purple shorts, plain sneakers, always with a microfiber cloth); Bernardinho (tiny chubby yellow chick mechanic, red cap backwards, blue overalls); Neném (small scruffy caramel mutt dog, floppy ear); Cara de Pato (thin rival man, slicked hair, long nose, crooked smirk, no glasses, black jacket). Dialogue in Brazilian Portuguese. Cara de Pato walks around the classic car and knocks on the hood with his knuckles, mocking, while Boca Abertinha frowns. Cara de Pato: "Boca Abertinha, essa lata não faz zero a cem nem empurrada."'
        ),
    ),
    Shot(
        shot_id='S05',
        block='aposta',
        duration_s=10,
        camera='Campo / contracampo',
        dialogue="Boca: 'Então aposta, Cara de Pato. Arrancada na reta, no cronômetro.' Cara de Pato: 'Fechado! Quem perder paga a oficina!'",
        prompt_9_16=(
            'Vertical 9:16 Pixar-style 3D animation, cinematic, same cozy mechanic workshop, a polished colorful classic car, no logos or brand names anywhere, only ONE of each character, no duplicates. Characters: Boca Abertinha (young guy, messy beachy brown hair, white tank top, purple shorts, plain sneakers, always with a microfiber cloth); Bernardinho (tiny chubby yellow chick mechanic, red cap backwards, blue overalls); Neném (small scruffy caramel mutt dog, floppy ear); Cara de Pato (thin rival man, slicked hair, long nose, crooked smirk, no glasses, black jacket). Dialogue in Brazilian Portuguese. Shot-reverse-shot. Boca Abertinha spins his cloth calmly: "Então aposta, Cara de Pato. Arrancada na reta, no cronômetro." Cara de Pato pulls a digital stopwatch from his pocket and grins: "Fechado! Quem perder paga a oficina!"'
        ),
    ),
    Shot(
        shot_id='S06',
        block='aposta',
        duration_s=8,
        camera='Close no Bernardinho cochichando',
        dialogue="Bernardinho: 'Boca Abertinha, pneu mal calibrado perde aderência na largada. Amanhã cedo eu acerto.'",
        prompt_9_16=(
            'Vertical 9:16 Pixar-style 3D animation, cinematic, same cozy mechanic workshop, a polished colorful classic car, no logos or brand names anywhere, only ONE of each character, no duplicates. Characters: Boca Abertinha (young guy, messy beachy brown hair, white tank top, purple shorts, plain sneakers, always with a microfiber cloth); Bernardinho (tiny chubby yellow chick mechanic, red cap backwards, blue overalls); Neném (small scruffy caramel mutt dog, floppy ear); Cara de Pato (thin rival man, slicked hair, long nose, crooked smirk, no glasses, black jacket). Dialogue in Brazilian Portuguese. Close-up: Bernardinho pulls Boca Abertinha down by the shirt and whispers, holding a tire pressure gauge: "Boca Abertinha, pneu mal calibrado perde aderência na largada. Amanhã cedo eu acerto."'
        ),
    ),
    Shot(
        shot_id='S07',
        block='sabotagem',
        duration_s=10,
        camera='Noite, luz azulada, câmera baixa',
        dialogue="Neném rosna. Cara de Pato (cochichando): 'Shhh, Neném... bonzinho...'",
        prompt_9_16=(
            'Vertical 9:16 Pixar-style 3D animation, cinematic, same cozy mechanic workshop, a polished colorful classic car, no logos or brand names anywhere, only ONE of each character, no duplicates. Characters: Boca Abertinha (young guy, messy beachy brown hair, white tank top, purple shorts, plain sneakers, always with a microfiber cloth); Bernardinho (tiny chubby yellow chick mechanic, red cap backwards, blue overalls); Neném (small scruffy caramel mutt dog, floppy ear); Cara de Pato (thin rival man, slicked hair, long nose, crooked smirk, no glasses, black jacket). Dialogue in Brazilian Portuguese. Night, the workshop is dark with blue moonlight. Cara de Pato sneaks in on tiptoe with a flashlight and opens the classic car\'s hood to tamper with the engine. Neném, sleeping on the crate, opens one eye and growls. Cara de Pato, whispering nervously: "Shhh, Neném... bonzinho..."'
        ),
    ),
    Shot(
        shot_id='S08',
        block='tombo',
        duration_s=10,
        camera='Rastreamento no chão, câmera lenta no tombo',
        dialogue="Bernardinho: 'Inspeção noturna, Cara de Pato? Boa, Neném!'",
        prompt_9_16=(
            'Vertical 9:16 Pixar-style 3D animation, cinematic, same cozy mechanic workshop, a polished colorful classic car, no logos or brand names anywhere, only ONE of each character, no duplicates. Characters: Boca Abertinha (young guy, messy beachy brown hair, white tank top, purple shorts, plain sneakers, always with a microfiber cloth); Bernardinho (tiny chubby yellow chick mechanic, red cap backwards, blue overalls); Neném (small scruffy caramel mutt dog, floppy ear); Cara de Pato (thin rival man, slicked hair, long nose, crooked smirk, no glasses, black jacket). Dialogue in Brazilian Portuguese. Slapstick: Neném leaps and tugs the floor-jack handle; Cara de Pato slips on the smooth floor and falls, sockets flying and rolling across the floor. The lights snap on: Bernardinho stands at the switch, wings crossed: "Inspeção noturna, Cara de Pato? Boa, Neném!"'
        ),
    ),
    Shot(
        shot_id='S09',
        block='fechamento',
        duration_s=10,
        camera='Plano geral, fade no final',
        dialogue="Boca Abertinha: 'Acho que a oficina não gostou da sua inspeção, Cara de Pato.'",
        prompt_9_16=(
            'Vertical 9:16 Pixar-style 3D animation, cinematic, same cozy mechanic workshop, a polished colorful classic car, no logos or brand names anywhere, only ONE of each character, no duplicates. Characters: Boca Abertinha (young guy, messy beachy brown hair, white tank top, purple shorts, plain sneakers, always with a microfiber cloth); Bernardinho (tiny chubby yellow chick mechanic, red cap backwards, blue overalls); Neném (small scruffy caramel mutt dog, floppy ear); Cara de Pato (thin rival man, slicked hair, long nose, crooked smirk, no glasses, black jacket). Dialogue in Brazilian Portuguese. Boca Abertinha arrives in pajamas, still holding his cloth, and smirks at Cara de Pato on the floor; Neném sits triumphantly on the stolen stopwatch. Boca Abertinha: "Acho que a oficina não gostou da sua inspeção, Cara de Pato." Slow fade to black.'
        ),
    ),
]


def load_queue(path: Path) -> list[Shot]:
    if not path.exists():
        save_queue(path, DEFAULT_SHOTS)
        return list(DEFAULT_SHOTS)
    data = json.loads(path.read_text(encoding="utf-8"))
    return [Shot(**item) for item in data]


def save_queue(path: Path, shots: list[Shot]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = [asdict(s) for s in shots]
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")


def format_mmss(seconds: int) -> str:
    mins, secs = divmod(max(0, seconds), 60)
    return f"{mins}:{secs:02d}"


def cmd_status(shots: list[Shot]) -> None:
    total_s = sum(s.duration_s for s in shots)
    approved_s = sum(s.duration_s for s in shots if s.status == "aprovado")
    diff_s = TARGET_SECONDS - total_s

    print(f"Total na fila: {total_s}s ({format_mmss(total_s)}) | Meta: {TARGET_SECONDS}s ({format_mmss(TARGET_SECONDS)})")
    if diff_s == 0:
        print("Alinhamento: EXATO.")
    elif diff_s > 0:
        print(f"Alinhamento: FALTAM {diff_s}s para fechar a meta.")
    else:
        print(f"Alinhamento: EXCEDEU em {-diff_s}s.")
    print(f"Aprovados: {approved_s}s ({format_mmss(approved_s)})\n")

    for s in shots:
        file_info = f" -> {s.output_file}" if s.output_file else ""
        print(f"[{s.shot_id}] ({s.duration_s:>2}s) [{s.status:<9}] {s.block}: {s.dialogue}{file_info}")


def cmd_next(shots: list[Shot]) -> None:
    for s in shots:
        if s.status in ("pendente", "sem_cota"):
            print(f"Próximo plano: {s.shot_id} ({s.duration_s}s, status={s.status})")
            print(f"Câmera: {s.camera}")
            print(f"Fala: {s.dialogue}")
            print(f"Prompt 9:16:\n{s.prompt_9_16}")
            return
    print("Nenhum plano pendente ou sem_cota. Fila concluída!")


def cmd_set_status(path: Path, shots: list[Shot], shot_id: str, status: str, output_file: str = "") -> None:
    if status not in VALID_STATUSES:
        raise ValueError(f"Status inválido '{status}'. Use um de: {', '.join(VALID_STATUSES)}")
    for s in shots:
        if s.shot_id.upper() == shot_id.upper():
            s.status = status  # type: ignore[assignment]
            if output_file:
                s.output_file = output_file
            save_queue(path, shots)
            print(f"Atualizado {s.shot_id} -> status={s.status}")
            return
    raise KeyError(f"Plano '{shot_id}' não encontrado.")


def cmd_set_prompt(path: Path, shots: list[Shot], shot_id: str, prompt: str) -> None:
    for s in shots:
        if s.shot_id.upper() == shot_id.upper():
            s.prompt_9_16 = prompt
            save_queue(path, shots)
            print(f"Prompt atualizado para {s.shot_id}.")
            return
    raise KeyError(f"Plano '{shot_id}' não encontrado.")


def cmd_export_concat(shots: list[Shot], out_file: Path) -> None:
    lines = []
    for s in shots:
        target = s.output_file or f"clips/{s.shot_id}.mp4"
        lines.append(f"file '{target}'")
    out_file.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Lista de concatenação salva em {out_file}")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Gerenciador de fila 9:16 da oficina (meta 1:20).")
    parser.add_argument("--file", type=Path, default=Path("storyboard_oficina.json"), help="Caminho do JSON.")
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("status", help="Exibe duração total, diferença para 1:20 e status dos planos.")
    sub.add_parser("next", help="Mostra o próximo prompt pronto para gerar.")

    p_status = sub.add_parser("set-status", help="Atualiza o status de um plano.")
    p_status.add_argument("shot_id")
    p_status.add_argument("status", choices=VALID_STATUSES)
    p_status.add_argument("--output", default="", help="Caminho do clipe gerado (ex: clips/S01.mp4).")

    p_prompt = sub.add_parser("set-prompt", help="Atualiza o prompt 9:16 de um plano.")
    p_prompt.add_argument("shot_id")
    p_prompt.add_argument("prompt")

    p_export = sub.add_parser("export-ffmpeg", help="Gera inputs.txt para ffmpeg concat.")
    p_export.add_argument("--out", type=Path, default=Path("inputs.txt"))
    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    shots = load_queue(args.file)

    if args.command == "status":
        cmd_status(shots)
    elif args.command == "next":
        cmd_next(shots)
    elif args.command == "set-status":
        cmd_set_status(args.file, shots, args.shot_id, args.status, args.output)
    elif args.command == "set-prompt":
        cmd_set_prompt(args.file, shots, args.shot_id, args.prompt)
    elif args.command == "export-ffmpeg":
        cmd_export_concat(shots, args.out)


if __name__ == "__main__":
    main()
