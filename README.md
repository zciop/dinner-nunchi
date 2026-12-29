# 🍗 회식 문자 눈치 게임 · Dinner Nunchi

**금요일 팀 단톡방 생존기** — a tiny, single-file Korean text-choice game about surviving Friday company-dinner messages without losing your will to leave on time.

**플레이:** https://zciop.github.io/dinner-nunchi/

---

## 한국어

금요일 오후 2시, 팀 단톡방에 첫 문자가 올라온다.
치맥, 2차, 노래방, 다음 날 후속 단톡까지 — **8라운드**의 회식 문자 속에서 세 가지 게이지를 지켜야 한다.

- 🌙 **칼퇴 의지** / 👀 **눈치** / 🤝 **호감도** — 셋 중 하나라도 0이 되면 즉시 **조기 엔딩**
- 매 라운드 세 가지 답장 중 하나를 선택: **뻔뻔 칼퇴형 · 능글 회피형 · 과잉 충성형**
- 선택 직후 팀장님·동기·막내의 실제 리액션 말풍선과 게이지 실시간 증감
- **엔딩 7종** (조기 엔딩 3종 + 최종 생존 4종), 엔딩 카드 결과 복사, `localStorage` 엔딩 도감 수집

### 특징
- 단일 `index.html` — Vanilla JS, 빌드 없음, **외부 폰트·CDN·네트워크 요청 0**
- PC(1440×900) / 모바일(390×844) 반응형, 콘솔 에러 0
- 키보드 지원: `1` `2` `3` 답장 선택, `Enter` 다음 / 시작 / 다시 도전

### 엔딩 목록
| # | 엔딩 | 조건 |
|---|------|------|
| 1 | 🎤 노래방 3차 부장님 직속 | 칼퇴 의지 0 |
| 2 | 🧊 영원히 기억되는 아싸 | 눈치 0 |
| 3 | 📵 단톡방 읽씹의 전설 | 호감도 0 |
| 4 | 🌙 칼퇴의 신 | 8라운드 생존 · 칼퇴 의지 최고 |
| 5 | 🍯 능글의 달인 | 8라운드 생존 · 눈치 최고 |
| 6 | 🍗 회식의 영혼 | 8라운드 생존 · 호감도 최고 |
| 7 | ⚖️ 골든 밸런서 | 8라운드 생존 · 세 게이지 균형 |

---

## English

**Dinner Nunchi** is a single-file, zero-dependency browser game (Vanilla JS) set in a Korean team's group chat on a Friday afternoon. Pick one of three replies to each dinner invite — **bold early-exit**, **sly dodge**, or **over-loyal** — and keep three gauges alive: *Will to Leave*, *Nunchi (reading the room)*, and *Affection*. If any gauge hits 0 you get an immediate early ending; survive all 8 rounds for one of 4 final endings. 7 endings total, saved to a `localStorage` collection, with a copyable result card.

- No build step, no external fonts/CDNs, no network requests.
- Responsive at 1440×900 and 390×844; keyboard `1` `2` `3` + `Enter`.

## Run locally
Open `index.html` in any browser. That's it.

## Deploy
GitHub Pages via Actions (`.github/workflows/pages.yml`), source = GitHub Actions.

## License
MIT © 2026 zciop — see [LICENSE](LICENSE).
