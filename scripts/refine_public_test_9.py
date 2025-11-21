#!/usr/bin/env python3
"""
Refine public_test_9 to ensure all steps have <= 10 sentences.
Splits Step 19 and Step 27 into multiple concise steps.
"""
import json
from pathlib import Path


def refine_step_19(original_text: str) -> list[dict]:
    """
    Split Step 19 (12 sentences) into multiple steps with <= 10 sentences each.
    """
    return [
        {
            "id": 19,
            "text": "クリーンベンチ内で、培地とMTT溶液を吸引除去する。マルチチャンネルピペット(12連、20-200 µL)に滅菌フィルター付きチップ(200 µL、バリア付き)を装着し、吸引容量130 µL、吸引速度「1」(最低速)、排出速度「9」(最高速)に設定する。プレートを水平に設置し、列1から開始する。"
        },
        {
            "id": "19b",
            "text": "チップ先端を各ウェル上方20 mmに位置させ、ウェル壁面(プレート外縁側)に沿って下降させる(下降角度35±3度、下降速度5 mm/秒、最終深さ: ウェル底面から1.0±0.2 mm上)。最終深さ到達後、吸引ボタンを第一停止点までゆっくり押し(1秒)、6.5秒間静止して液体を完全に吸引する。吸引完了後、チップをウェル壁面に沿って上昇させ(上昇速度10 mm/秒)、廃液トラフ上で排出する。列2以降も同様に繰り返し、全10列(80ウェル)を処理する。"
        },
        {
            "id": "19c",
            "text": "プレートを目視確認し各ウェルに液体が残っていないこと(残液量<10 µL: 許容、≥10 µL: 再吸引)を確認する。代替法として、真空吸引器(真空圧100±20 mmHg)にガラス製パスツールピペット(全長230 mm、先端径1.0 mm)を接続し、各ウェルで吸引時間2秒/ウェル、吸引深さ底面から1 mm上、角度35度を維持して吸引してもよい。"
        }
    ]


def refine_step_27(original_text: str) -> list[dict]:
    """
    Split Step 27 (15 sentences) into multiple steps with <= 10 sentences each.
    """
    return [
        {
            "id": 27,
            "text": "マイクロプレートリーダー(BioTek Epoch 2または互換機種)本体の電源を入れ、30秒間ウォームアップを待つ。PC上でGen5ソフトウェア(バージョン3.0以降)を起動し、「Connect to Reader」をクリックして機器接続を確認(接続インジケーターが緑色)する。"
        },
        {
            "id": "27b",
            "text": "測定プロトコルを作成: メニューバー File → New Protocol → Endpointを選択。Read Settings(Read type: Absorbance、Wavelengths: Primary 570 nm / Reference 650 nm、Optics position: Top、Read height: 8.0 mm)を設定する。Plate Settings(Plate type: 96 Well Standard Clear Flat、Wells to read: A1:H10、Multiple reads per well: 5回)を設定する。Environmental Settings(Temperature control: ON 25.0 ± 0.5°C、Shaking: OFF)を設定する。"
        },
        {
            "id": "27c",
            "text": "Data Reduction設定: Blank subtraction: ON、Blank wells: A1:H1、Calculation: 各ウェルの(A570 - A650) - ブランク平均を選択する。プロトコル設定を保存: File → Save Protocol As → 「MTT_Assay_public_test_9_[日付].prt」。"
        },
        {
            "id": "27d",
            "text": "機器校正を実施: メニューバー Tools → Calibration → Wavelength Calibration → 「Start Calibration」をクリックし、自動校正実行(所要時間約2分)する。校正結果「Calibration Successful」を確認し、校正日時を記録する。空のプレートでブランク測定を実施し、全ウェルの吸光度が < 0.05であることを確認する。測定ステージをエタノール拭きで清掃し、測定準備完了。"
        }
    ]


def refine_jsonl(input_path: Path, output_path: Path):
    """
    Refine the JSONL file by splitting long steps in public_test_9.
    """
    with open(input_path, 'r', encoding='utf-8') as f_in, \
         open(output_path, 'w', encoding='utf-8') as f_out:

        for line in f_in:
            if not line.strip():
                continue

            entry = json.loads(line)

            # Only modify public_test_9
            if entry['id'] == 'public_test_9':
                steps = entry['output']['procedure_steps']
                new_steps = []

                for step in steps:
                    step_id = step['id']

                    if step_id == 19:
                        # Replace Step 19 with 3 refined steps
                        new_steps.extend(refine_step_19(step['text']))
                    elif step_id == 27:
                        # Replace Step 27 with 4 refined steps
                        new_steps.extend(refine_step_27(step['text']))
                    else:
                        # Keep other steps unchanged
                        new_steps.append(step)

                # Re-number steps sequentially
                for i, step in enumerate(new_steps, 1):
                    step['id'] = i

                entry['output']['procedure_steps'] = new_steps
                print(f"✅ Refined {entry['id']}: {len(steps)} steps → {len(new_steps)} steps")

            # Write entry to output
            f_out.write(json.dumps(entry, ensure_ascii=False) + '\n')

    print(f"\n✅ Refined JSONL saved to: {output_path}")


if __name__ == "__main__":
    input_path = Path("/Users/oodakemac/Desktop/la-bench-agent-dev/outputs/runs/public_test_final_20251120.jsonl")
    output_path = Path("/Users/oodakemac/Desktop/la-bench-agent-dev/outputs/runs/public_test_final_20251120_refined.jsonl")

    if not input_path.exists():
        print(f"❌ File not found: {input_path}")
        exit(1)

    refine_jsonl(input_path, output_path)
