# 特典2 ハンドブックの作り方（2026-11-30）

原稿（`../特典2_自分の一番の味方になるハンドブック_原稿.md`）から、スマホ縦（1080×1920）のPDFを作る。

1. フォント（Noto Sans JP / Noto Serif JP）を入れる：`npm pack @expo-google-fonts/noto-sans-jp @expo-google-fonts/noto-serif-jp` → 展開して 400Regular と 700Bold の ttf を `~/.fonts` へコピー → `fc-cache -f`
2. `python3 build_handbook.py <原稿.md> handbook.pptx`
3. `soffice --headless --convert-to pdf handbook.pptx`

- 原稿の文章を直したら、2〜3をやり直すだけで同じレイアウトのPDFができる
- 色（2026-11-30 ちほさん指定・特典動画のスライドに合わせる）：背景 薄いブルー #EDF7FF／見出し 明朝・ブラウン #6B5850／本文 #4F433D／ラベル・縦ライン ネイビー #2B5280／英字・強調 ブルー #4A90D9／枠 ベージュ #C8B48A／ハイライト 水色 #D0ECF3／番号の丸 #7FA9D9
- Canvaの自動生成（create-design）は文章を書き換えるので使わない。PPTXはCanvaのアップロードで受け付けられない（2026-11-30）
