# 제6장 스왑 — 강의 영상 생성기

교재 pp.113–129(이자율 스왑, 가치 계산, 통화 스왑)를 슬라이드 + 한국어 TTS 내레이션 강의 영상으로 만든다.

- **TTS**: [Supertone/supertonic-2](https://huggingface.co/Supertone/supertonic-2) (ONNX, 한국어 지원), 여성 음성 `F1`
- **슬라이드**: HTML/SVG → Playwright로 문장마다 캡처. 설명 중인 부분은 형광펜·빨간 테두리·원·점선 박스로 강조
- **영상**: ffmpeg (단계 전환 시 페이드, 하단 자막, 진행 막대)

## 파일
| 파일 | 역할 |
|---|---|
| `lecture.py` | 슬라이드 내용 + 단계별 내레이션 (수정은 여기서) |
| `svgkit.py` | 도식(박스·화살표·강조) 헬퍼 |
| `deck.css` | 슬라이드 스타일 |
| `tts.py` | Supertonic-2 ONNX 실행기 |
| `render.js` | 프레임 캡처 (Playwright) |
| `build.py` | 전체 파이프라인 |

## 실행
```bash
pip install onnxruntime soundfile numpy huggingface_hub
HF_HUB_DISABLE_XET=1 python3 -c "from huggingface_hub import snapshot_download; snapshot_download('Supertone/supertonic-2', local_dir='supertonic-2')"
python3 -I build.py ./supertonic-2 --voice F1      # 목소리: F1~F5, 속도: --speed 1.05
python3 -I build.py --only-html                     # 슬라이드 미리보기만
```
결과: `out/lecture.mp4`

참고: 교재 123쪽의 가중치 `0.6 × 6.6754% + 0.4 × 7.0%`는 `2/3, 1/3`의 오기여서 강의에서는 바로잡았다 (그래야 6.7836%가 나온다).
120–122쪽 사진이 없어서 선도이자율 값(7.2667%, 7.4003% 등)은 기간구조에서 다시 계산했다. 결과값 −0.1908, −0.3740, −0.3904는 교재와 일치한다.
