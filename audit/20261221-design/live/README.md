# Piste トップページの実写映像

全288コマ、24fps、12秒、音声なし。各場面は3秒。0秒から相談、3秒からメール返信の例、6秒から導入・定着支援、9秒からは操作できる3つのバッジをHTMLで映像の上に表示する。12秒で冒頭の静止画、見出し、相談ボタンに戻り、再生操作ボタンを非表示にする。ヒーロー直下にもバッジを常設する。メールの画面は動画用に作成した架空のやりとりで、実際の顧客情報は含まない。出演者はストック映像のモデル。Pisteのスタッフや顧客の紹介、導入事例の証言として使用しない。

## 素材

[Pexels ライセンス](https://www.pexels.com/legal-pages/license/)の動画を使用。配布ページで確認した日付は2026年12月21日。

- 0〜71コマ　[RDNE Stock project / A Woman Talking to a Coworker in an Office](https://www.pexels.com/video/a-woman-talking-to-a-coworker-in-an-office-7844921/)。「Japan」「Japanese」のタグを確認。出演者個人の国籍は未確認。
- 72〜87コマ　[ROMAN ODINTSOV / Close-Up Video of Hands Typing on a Laptop](https://www.pexels.com/video/close-up-video-of-hands-typing-on-a-laptop-5901174/)
- 88〜143コマ　[Max Vakhtbovych / A Man Typing Using a Laptop](https://www.pexels.com/video/a-man-typing-using-a-laptop-6771499/)
- 144〜223コマ　[RDNE Stock project / People Working Together](https://www.pexels.com/video/people-working-together-7844847/)
- 224〜287コマ　バッジ表示中は直前のコマを保持。

## 再生成

HPリポジトリのルートから実行。macOSのヒラギノ角ゴシック W4〜W6、OpenCV、NumPy、Pillow、ffmpeg、cwebp を使用。素材は公開用フォルダの外に取得する。

```bash
work="$(mktemp -d)"
for source in 7844921-hd_1920_1080_30fps 5901174-uhd_4096_2160_30fps 6771499-hd_1920_1080_30fps 7844847-hd_1920_1080_30fps; do
  id="${source%%-*}"
  curl -fsSL "https://videos.pexels.com/video-files/$id/$source.mp4" -o "$work/piste-$id.mp4"
done
bash audit/20261221-design/live/encode.sh "$work"
echo "$work"
```

piste-office.mp4 と piste-office-small.mp4 は site/media/ に、piste-office.webp は site/images/ に配置する。映像の切り替えと見出しのタイミングを変更する場合は site/js/hero-flight.js の render も更新する。
