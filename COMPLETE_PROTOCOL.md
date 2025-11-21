“Completed protocol”は、自然言語のプロトコルを「構文レベルで構造化」したうえで、「意味論レベルで欠落情報を補完」し、各操作の入出力（試薬・中間生成物）や制約を完全に埋めて実行可能にする段階です。要点は次の通りです。

- すべての条件・パラメータの明示化（温度・時間・速度・pH・濃度・容器・デバイスなど）。人間が暗黙に補ってきた情報は機械には必須で、例えば「室温」は具体値の範囲が必要です。

“an automation system necessitates explicit information… consider ‘Stir … at room temperature’… humans understand 20–25°C; machines require explicit information regarding such implicit details.”

- 必要パラメータの欠落をゼロにする（未知の未知への対処）。例えば「遠心する」は速度や時間が未記載のままでは不可。

“does not specify the key controlling parameter, speed or duration, for the ‘centrifuge’ operation… Both human and machines require every parameter of operations to be grounded.”

- 操作間の入出力（試薬フロー）の明確化とライフサイクル管理（どの操作で何を定義し、どこで消費されるか）。

“Reagent flow indicates the transfer of reagents among operations… tracking the kills and defines of an operation.”

- 実行時の空間・時間制約の検査（容器容量、安全性、順序依存）。例えば連続添加から最小容量を推定し、過積載を防ぐ。

“given ‘Add 35 mL…’ and ‘Add 25 mL…’, an experimenter can deduce minimal capacity comes over 60 mL… machines need a pre-execution verification mechanism.”

以下、論文の趣旨に沿った「不足→完成」例です（生物系の一般操作を想定）。

- 不十分: Incubate cells at room temperature.
完成: Incubate cells at 22–25°C for 30 min in a humidified incubator with 5% CO2; plate 12‑well (2 mL per well), lid closed; agitation off; record start/end timestamps and well IDs.

“…automation system necessitates explicit information regarding such implicit details… ‘room temperature’ denotes 20–25°C.”

- 不十分: Centrifuge the sample after adding the enzyme.
完成: Add Enzyme X at final 1 U/mL to 1.0 mL sample in 1.5 mL microcentrifuge tube; invert 5 times; centrifuge at 12,000 × g for 5 min at 4°C; brake on; decant supernatant; retain 100 µL pellet resuspension buffer (PBS pH 7.4).

“does not specify… speed or duration… every parameter… should be grounded.”

- 不十分: Split the mixture equally into two flasks.
完成: Mixture total 80 mL; split into two 50 mL round‑bottom flasks, 40 mL each; verify flask nominal ≥50 mL, working volume ≤80% (≤40 mL) to avoid boil‑over; label Flask‑A/B; continue with parallel stirring at 300 rpm, 25°C for 10 min.

“capacity… is undetectable by analyzing single operations alone… need… verification mechanism.”

- 不十分: Stir until dissolved.
完成: Add 10 g NaCl to 100 mL distilled water at 80°C in 250 mL beaker; stir at 600 rpm for 5 min using magnetic stirrer (Ø 25 mm bar); if particulates remain, extend by 2 min; log mass balance and final conductivity.

“operations and their corresponding parameters… must be represented precisely… extraction of keys and values.”

- 不十分: Repeat titration until endpoint.
完成: Titrate 0.1 M HCl into 50 mL NaOH (0.1 M) under continuous stirring (300 rpm, 25°C); measure pH every 2 s; loop condition: stop when pH change <0.01 over 10 s around equivalence (pH ~7.0); record titrant volume and curve; flush burette (3×, DI water) before next loop.

“non-linear control flows such as iterative loops… signal and operational domain must be matched.”

さらに、Completed protocolでは次を満たすのが望ましいです。

- 操作依存（制御フロー）と試薬依存（試薬フロー）の両グラフが矛盾なくリンクしている。

- 受容状態（最終ステップ時に未消費の定義済み試薬が残らない）に到達できる。

- 容器・機器の容量・仕様を超えないこと、危険組合せ（例：熱不安定成分の加熱）が動的文脈で回避されている。

“accepting state… memory is empty at the end… dynamically check the correctness of execution both spatially and temporally.”

このレベルまで詳細化できれば、エージェントが“手順の意味論的欠落なし＋実行安全”を満たすプロトコルとして扱えます。