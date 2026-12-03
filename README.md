# 통학이 — AI 통학버스 미하차 교차검증 · 안전관리 서비스 (API 서버)

통학이는 통학버스 기사가 운행 시작(승차)과 종점(하차) 때 차량 내부 사진을 찍어 올리면, 서버가 YOLO로 인원을 세고 승차 인원과 비교해 미하차(차 안에 남은 아이) 의심을 판정하는 서비스입니다. 의심되면 기사·관리자·보호자에게 앱 알림과 FCM 푸시를 보내고, 기사가 차량 내부를 직접 확인한 뒤 사유를 남겨야 운행을 종료할 수 있습니다.

사진은 별도 카메라 없이 운전석·조수석 헤드레스트에 단 거치대의 기사 휴대폰으로 찍습니다. 운행 중에는 거치만 하고, 탑승 완료와 종점 하차 때만 촬영합니다.

- 앱(기사 / 학부모): [hjiwoong/final_project_app](https://github.com/hjiwoong/final_project_app) (Flutter)
- 관리자 웹: 이 서버의 `/admin/` (정적 파일 `web/`)
- API 문서: 서버 실행 후 `/docs` (Swagger)
- 배포 주소: https://afoot-handrail-pod.ngrok-free.dev (관리자 웹 `https://afoot-handrail-pod.ngrok-free.dev/admin/`, API 문서 `https://afoot-handrail-pod.ngrok-free.dev/docs`)
- 배포 방식: 팀원 PC에서 서버를 실행하고 ngrok으로 외부 HTTPS 주소를 붙여 운영 ('배포 (ngrok)' 참고)

> AI 판정은 기사의 하차 확인 의무를 대신하지 않는 보조 수단입니다. 판정 결과와 관계없이 기사가 차량 내부를 직접 확인해야 운행이 종료됩니다.

## 시스템 구성

<p align="center"><img src="docs/images/architecture.jpg" width="900" alt="시스템 아키텍처"></p>

<p align="center"><img src="docs/images/service-flow.jpg" width="900" alt="서비스 흐름도"></p>

## 주요 기능

| 사용자 | 기능 |
|---|---|
| 기사 (앱) | 배정 버스·출발 예정 시각 확인, 운행 시작, 탑승 지도에서 정류장별 승차 완료 기록, 승차·종점 사진 촬영 → 인원 판정, 재촬영, 안전 확인 후 운행 종료, 운행 이력·출결 확인(결석 사유·첨부 보기), 알림·AI 대응 안내 |
| 학부모 (앱) | 회원가입 약관 동의, 자녀 연결 요청, 자녀 통학 위치 등록, 결석 신청(날짜·기간, 사유·첨부, 신청 즉시 반영), 버스 운행 상태·실시간 위치, 오늘 승하차 시각·승하차 기록 달력, 미하차·운행 시작·종료·미출발 알림, 경고 상세·AI 대응 수칙, AI 챗봇, 계정 삭제 |
| 관리자 (웹) | 대시보드(요약 카드별 목록 미리보기, 알림 지연 포함), 출결 관리(월별 달력, 날짜별 결석·사유·첨부), 경고·운행 실시간 확인과 처리, 자녀 연결 승인, 학생·보호자 관리, 기사 계정 등록, 버스·배정·출발 예정 시각 관리 |

### 관리자 웹 화면

| 대시보드 | 경고 관리 |
|:---:|:---:|
| <img src="docs/images/admin-dashboard.jpg" width="420" alt="대시보드"> | <img src="docs/images/admin-alerts.jpg" width="420" alt="경고 관리"> |
| **경고 상세·조치 이력** | **운행 상세** |
| <img src="docs/images/admin-alert-detail.jpg" width="420" alt="경고 상세"> | <img src="docs/images/admin-trip-detail.jpg" width="420" alt="운행 상세"> |

## 결과 요약

| 항목 | 목표 | 결과 |
|---|---|---|
| 인원 카운트 정확도 (±1명 이내 사진 비율) | 80% 이상 | 98.5% (Test 66장 중 65장, 정확히 일치 83.3%) |
| 미하차 감지 정확도 (사람이 남은 사진에서 경고가 나는 비율) | 90% 이상 | 90.7% (43장 중 39장) |
| 사진 업로드 → 알림 지연 | 평균 5초 이내 | 4.78초 (시연 운행 알림 15개 평균, 로컬 서버) |
| 기능 테스트 (테스트 결과서) | - | 44개 항목 통과 |

학습·평가 데이터는 아동 사진이나 인터넷 이미지 대신 팀원이 시연 차량에서 직접 촬영한 사진 216장입니다(성인 팀원, 비공개 보관). AI 생성 이미지로 먼저 학습했지만 실제 차량 사진에서 성능이 나빠 직접 촬영 사진으로 바꿨습니다. 놓친 사례는 누운 자세와 아주 어두운 사진이었으며, 어두운 경우는 촬영 전 실내등을 모두 켜도록 기사 앱에서 안내합니다.

## 팀

개발 기간: 2026.10.12 ~ 2026.11.30

| 이름 | 담당 |
|---|---|
| 전지웅 | 팀장, 서버·DB, AI 모델 학습·AI 연계, 앱·관리자 웹 최종 통합 |
| 김태환 | DB 설계, 관리자 웹 |
| 김지수 | AI 데이터, 기사 앱 |
| 김민지 | AI 데이터, 학부모 앱 |

## 기술 스택

| 구분 | 사용 기술 |
|---|---|
| 서버 | Python, FastAPI, Uvicorn, APScheduler |
| DB | MySQL (`bus_safety`), SQLAlchemy 2, PyMySQL |
| 인증 | JWT(HS256, 기본 720분, 역할로 관리자·학부모 구분), bcrypt, Google 로그인 |
| AI | Ultralytics YOLO (`ultralytics==8.4.182`, YOLO26s 전이학습), Google Gemini (요약·RAG·챗봇) |
| 알림 | Firebase Cloud Messaging(`firebase-admin`), SSE(`/stream/events`) |
| 위치 | 네이버 클라우드 Geocoding·지역 검색 API, Fernet 암호화 |
| 배포 | ngrok (팀원 PC의 서버를 외부 HTTPS 주소로 공개) |

## 데이터베이스 구조

<p align="center"><img src="docs/images/erd.jpg" width="900" alt="ERD"></p>

계정·학생/보호자·버스/운행·경고/알림 4개 영역, 18개 테이블로 구성됩니다.

## 폴더 구조

```
main.py               앱 생성, 라우터 등록, 스케줄러(미출발 알림·사진/첨부 삭제), 계정 삭제 작업, /health, /admin 마운트
core/                 JWT·비밀번호(security.py), 한국 시간(time.py)
database/             DB 연결(.env 읽기), 테이블 생성·마이그레이션
models/models.py      ORM 모델 (18개 테이블)
routers/              API 라우터 (user, bus, student, attendance, attendance_file, trip, alert, notification, rag, chat 등)
services/             인원 감지(detector), 판정(judge), Agent, LLM·RAG·챗봇, 푸시(notifier), 결석 마감, 사진·첨부 저장과 자동 삭제
migrations/           기존 DB에 적용할 SQL
knowledge/            RAG 지식 문서 (법령·매뉴얼 PDF, 대응 수칙 .md)
weights/              YOLO 가중치 (.pt)
web/                  관리자 웹 (HTML/JS)
tests/                서버 자동 테스트 (unittest, SQLite 메모리 DB)
seed_admin.py         첫 관리자 계정 생성 스크립트
```

테이블(18개): `users`, `terms_agreements`, `students`, `guardians`, `social_accounts`, `child_requests`, `attendances`, `attendance_files`, `buses`, `bus_students`, `trip_schedules`, `trips`, `trip_student_attendances`, `boarding_events`, `event_images`, `alerts`, `notifications`, `push_tokens`

## 실행 방법

1. Python 가상환경을 만들고 패키지를 설치합니다.
   ```
   pip install -r requirements.txt
   ```
   `ultralytics`는 학습·평가에 쓴 버전과 맞추기 위해 `8.4.182`로 고정했습니다.
2. MySQL에 `bus_safety` 데이터베이스를 만듭니다. 새 DB는 서버 시작 시 테이블이 자동 생성됩니다.
   ```sql
   CREATE DATABASE bus_safety DEFAULT CHARACTER SET utf8mb4;
   ```
   이미 쓰던 DB라면 `migrations/`의 SQL을 적용합니다 (`attendance_v3.sql`, `attendance_files_v1.sql`, `notification_category_fix.sql`, `remove_title_emoji.sql`).
3. `.env.example`을 복사해 `.env`를 만들고 값을 채웁니다 (아래 환경변수 표 참고). `.env`와 Firebase 서비스 계정 JSON은 저장소에 올리지 않습니다.
4. 첫 관리자 계정을 만듭니다. 스크립트에 적힌 기본 비밀번호는 만든 뒤 바로 바꾸세요.
   ```
   python seed_admin.py
   ```
5. 서버를 실행합니다.
   ```
   python main.py
   ```
   `0.0.0.0:8000`에서 실행됩니다. 같은 네트워크에서는 서버 PC의 IP(`http://<서버IP>:8000`)로 접속할 수 있고, 외부에서는 아래 ngrok 주소로 접속합니다.
6. `GET /health`로 DB·인원 감지 모드·푸시·AI 설정 상태를 확인합니다. 관리자 웹은 `/admin/`에서 엽니다.
7. 앱([final_project_app](https://github.com/hjiwoong/final_project_app))은 서버 주소를 넣어 실행·빌드합니다.
   ```
   flutter pub get
   flutter run --dart-define=API_BASE_URL=http://<서버IP>:8000
   ```

### 테스트

```
python -m unittest discover tests
```

`tests/`는 SQLite 메모리 DB로 약관 동의, 결석 신청(마감·주말·한 달 한도), 결석 첨부, 알림 필터, 미출발 알림을 확인합니다. 일부 테스트는 고정 날짜를 쓰므로, 그 날짜가 지나면 결석 마감 때문에 실패할 수 있습니다.

## 배포 (ngrok)

무료 클라우드 체험을 모두 써서, 팀원 PC에서 서버를 실행하고 [ngrok](https://ngrok.com)으로 외부 HTTPS 주소를 붙였습니다. 관리자 웹은 같은 서버의 `/admin/`이라 주소 하나로 앱·웹·API를 모두 씁니다.

1. 위 '실행 방법'대로 서버를 켭니다 (`python main.py`, 8000번 포트).
2. ngrok에 로그인 토큰을 등록하고 8000번 포트를 엽니다.
   ```
   ngrok config add-authtoken <ngrok 토큰>
   ngrok http 8000
   ```
   통학이는 ngrok 계정의 무료 고정 도메인을 써서, 다시 켜도 주소가 바뀌지 않습니다.
   ```
   ngrok http 8000 --url=afoot-handrail-pod.ngrok-free.dev
   ```
3. 화면의 `Forwarding` 주소(https://afoot-handrail-pod.ngrok-free.dev)로 접속합니다.
   - 관리자 웹: https://afoot-handrail-pod.ngrok-free.dev/admin/
   - API 문서: https://afoot-handrail-pod.ngrok-free.dev/docs
   - 상태 확인: https://afoot-handrail-pod.ngrok-free.dev/health
4. 앱은 이 주소를 넣어 APK를 빌드해 배포합니다.
   ```
   flutter build apk --release --dart-define=API_BASE_URL=https://afoot-handrail-pod.ngrok-free.dev
   ```

주의할 점
- 서버 PC가 꺼지거나 절전 모드에 들어가면 서비스가 멈춥니다. 미출발 알림·사진 삭제 같은 백그라운드 작업도 이 서버 안에서 돌기 때문에, 시연 기간에는 PC와 ngrok을 계속 켜 둡니다.
- `--url` 없이 실행하면 임시 주소가 나와 앱이 접속하지 못합니다. 위의 고정 도메인으로 실행하세요.
- 무료 ngrok 주소를 브라우저로 처음 열면 ngrok 안내 화면이 나옵니다. `Visit Site`를 누르면 관리자 웹으로 넘어갑니다. 앱의 API 호출에는 영향이 없습니다.
- 시연용 구성이라 실제 운영에서는 클라우드 서버와 고정 도메인, 별도 DB 서버가 필요합니다.

## 환경변수 (`.env`)

| 구분 | 변수 | 설명 (기본값) |
|---|---|---|
| DB | `DB_HOST`, `DB_PORT`, `DB_USER`, `DB_PASSWORD`, `DB_NAME` | MySQL 접속 정보 (`127.0.0.1`, `3306`, `root`, 빈 값, `bus_safety`). `DATABASE_URL`을 쓰면 이 값보다 우선 |
| 인증 | `JWT_SECRET`, `JWT_EXPIRE_MINUTES` | 토큰 서명 키(반드시 변경), 만료 시간(`720`) |
| 인증 | `GOOGLE_CLIENT_ID` | Google 로그인 클라이언트 ID (쉼표로 여러 개) |
| 위치 | `LOCATION_ENCRYPTION_KEY` | 자녀 주소·좌표 암호화 키 (Fernet). 없으면 서버 시작 중단 |
| 위치 | `NAVER_MAPS_CLIENT_ID`, `NAVER_MAPS_CLIENT_SECRET`, `NAVER_SEARCH_CLIENT_ID`, `NAVER_SEARCH_CLIENT_SECRET` | 네이버 Geocoding·지역 검색 API 키 |
| 인원 감지 | `DETECTOR_MODE` | `real` 실제 추론 / `mock` 시연용 가짜 결과 (`real`) |
| 인원 감지 | `YOLO_MODEL` / `YOLO_MODELS` | 사용할 모델 경로. 서비스는 `YOLO_MODEL`에 k5 하나 (아래 '사람 검출 모델' 참고) |
| 인원 감지 | `CONF_THRESHOLD`, `LOW_CONF_THRESHOLD`, `IOU_THRESHOLD`, `IMG_SIZE`, `DETECTOR_TIMEOUT_SEC` | 사람 판정 신뢰도(`0.1`, 성능 평가와 같은 값), 신뢰도 낮음 기준(`0.5`), 박스 병합 IoU(`0.5`), 입력 크기(`640`), 추론 제한 시간(`12`초) |
| 사진 | `UPLOAD_DIR`, `IMAGE_RETENTION_DAYS` | 사진 저장 폴더(`uploads`, 상대 경로면 서버 폴더 기준), 보관 기간(`14`일) |
| 결석 | `ATTENDANCE_DEADLINE_MINUTES` | 결석 신청·취소 마감. 출발 예정 시각 몇 분 전까지 받을지 (`30`) |
| 결석 | `MONTHLY_ABSENCE_LIMIT` | 자녀 한 명이 한 달에 결석할 수 있는 날 수 (`4`) |
| 결석 | `ATTENDANCE_FILE_RETENTION_DAYS` | 결석 사유 첨부 보관 기간 (없으면 `IMAGE_RETENTION_DAYS`, 기본 `14`일) |
| 푸시 | `FIREBASE_SERVICE_ACCOUNT_FILE` 또는 `GOOGLE_APPLICATION_CREDENTIALS`, `FCM_ANDROID_CHANNEL_ID` | Firebase 서비스 계정 JSON 경로(반드시 지정), Android 알림 채널(`safety_alerts`) |
| AI | `GEMINI_API_KEY`(또는 `GOOGLE_API_KEY`), `GEMINI_MODEL`, `GEMINI_EMBED_MODEL`, `GEMINI_EMBED_DIM`, `GEMINI_TIMEOUT_SEC`, `LLM_ENABLED`, `LLM_SEND_IMAGE`, `RAG_ENABLED`, `CHAT_ENABLED`, `AGENT_LLM_GUIDANCE`, `AGENT_ESCALATE_DARK`, `DARK_BRIGHTNESS_THRESHOLD` | 'AI 연계' 절 참고 |
| AI | `RAG_KNOWLEDGE_DIR`, `RAG_CHROMA_DIR` | 지식 PDF 폴더(`knowledge`), Chroma 벡터DB 저장 폴더(`chroma_db`) |
| AI | `INSTITUTION_PHONE` | 챗봇이 안내하는 기관 연락처 (시연용 `010-0000-0000`) |
| 기타 | `RELOAD` | `1`이면 코드 변경 시 자동 재시작 (개발용) |

## 사람 검출 모델

| 휴대폰 거치대 (헤드레스트 고정) | 촬영 각도 |
|:---:|:---:|
| <img src="docs/images/camera-mount.jpg" width="400" alt="휴대폰 거치대"> | <img src="docs/images/shooting-angle.jpg" width="400" alt="촬영 각도"> |

운전석·조수석 헤드레스트에 고정한 휴대폰이 30~40° 아래로 2·3·4열을 내려다보며, 탑승 완료와 종점 하차 때 두 번 촬영합니다.

서비스는 팀원이 시연 차량에서 직접 촬영한 사진으로 YOLO26s를 전이학습한 `weights/bus_person_k5_final_26s_1109_0926.pt`(k5, 최종 모델) **하나로** 사람을 셉니다. 같은 Test 66장 기준 인원 정확 일치율 0.833, 재현율 0.895로 이전 모델(k1~k4) 중 미하차 경고 누락이 가장 적었습니다. 사람 판정 신뢰도는 성능 평가와 같은 `0.1`을 씁니다. 학습 기록은 W&B `bus-safety-detection` 프로젝트에 있고, 자세한 수치는 노션의 AI 성능 평가 보고서를 참고하세요.

예전 모델(`bus_person_1029_0718.pt`)·COCO 모델(`yolo11s.pt`)과의 3개 모델 앙상블도 검토했지만, 함께 묶을 모델의 성능이 낮고 검출을 합치는 방식이라 창밖 행인 같은 오검출이 늘 수 있어 쓰지 않습니다. 앙상블 기능 자체는 실험용으로 남겨 두었습니다.

| 설정 | 동작 |
|---|---|
| `YOLO_MODEL=weights/bus_person_k5_final_26s_1109_0926.pt` | **서비스 설정.** 모델 하나로 추론 |
| `YOLO_MODELS=a.pt,b.pt,c.pt` | 쉼표로 적은 모델을 모두 불러 앙상블 추론 (실험용). 각 모델의 사람 박스를 합친 뒤 겹치는 박스를 억제해 중복 인원을 줄임. 있으면 `YOLO_MODEL`보다 우선 |
| 둘 다 비움 | `weights/`의 k5 모델 하나 사용 |

설정한 모델을 하나라도 불러오지 못하면 잘못된 결과를 내지 않도록 추론을 실패(`503`) 처리합니다. 신규 모델의 `passenger` 클래스와 COCO 모델의 `person` 클래스를 모두 사람으로 셉니다. 시연용 목업이 필요할 때만 `DETECTOR_MODE=mock`으로 바꾸세요.

창밖 행인을 더 세는 오검출은 관리자·기사가 사진으로 확인할 수 있고, 아이를 놓치는 것보다 낫다고 보고 그대로 두었습니다.

## 사진·첨부 보관과 자동 삭제

업로드된 승하차 사진은 `UPLOAD_DIR/trip_{운행ID}/`에 저장되며 `IMAGE_RETENTION_DAYS`(기본 14일)가 지나면 자동 삭제됩니다. 서버가 켜질 때와 이후 1시간마다 `services/image_retention.py`가 만료된 사진 파일과 `event_images` 행을 지우고 이벤트의 `image_path`를 비웁니다. 인원 수·판정 결과·경고 기록은 남습니다. 보관 기간이 기록되지 않은 예전 이벤트는 업로드 시각 기준으로 처리합니다. 사진은 관리자·기사 계정과, 긴급(미하차) 경고가 난 버스에 자녀가 탄 보호자만 볼 수 있습니다.

결석 사유 첨부파일은 `UPLOAD_DIR/attendance/`에 저장되며, 같은 작업이 `ATTENDANCE_FILE_RETENTION_DAYS`(기본 14일)가 지난 파일을 함께 지웁니다.

## 백그라운드 작업

| 작업 | 주기 | 내용 |
|---|---|---|
| 미출발 알림 | 1분 (APScheduler) | 출발 예정 시각 5분 후에도 운행이 시작되지 않으면 `NOT_STARTED` 알림 1회 |
| 사진·첨부 자동 삭제 | 서버 시작 직후, 이후 1시간 (APScheduler) | 보관 기간이 지난 승하차 사진과 결석 첨부 삭제 |
| 계정 삭제 | 1시간 (서버 비동기 작업) | 30일 유예가 끝난 학부모 계정 삭제 |

모든 작업이 서버 프로세스 안에서 돌기 때문에 최소 한 개의 API 인스턴스가 계속 실행 중이어야 합니다.

## 회원가입 약관 동의

| Method | Path | Description |
|---|---|---|
| `GET` | `/terms` | 필수 약관 목록(`type`, `title`, `version`, `required`). 인증 불필요 |
| `GET` | `/me/agreements` | 내 약관 동의 이력 조회 |
| `POST` | `/me/agreements` | 기존 학부모가 현재 약관에 동의 (일부만 제출 가능, 응답의 `pending_terms`에 남은 약관 표시) |

인증 없이 `GET /terms`를 호출하면 필수 약관의 `type`, `title`, `version`, `required` 목록을 반환합니다. 일반 회원가입(`POST /auth/signup`)과 신규 Google 가입(`POST /auth/google`)에는 응답의 세 약관에 대한 동의를 다음 형식으로 `agreements`에 포함해야 합니다.

```json
{"agreements": [
  {"term_type": "COOKIE", "term_version": "2026-11-18"},
  {"term_type": "TERMS", "term_version": "2026-11-18"},
  {"term_type": "PRIVACY", "term_version": "2026-11-18"}
]}
```

약관이 누락되거나 버전이 현재 버전과 다르면 가입이 거부됩니다. 앱은 가입 직전에 현재 버전을 조회합니다. 기존 Google 계정 로그인과 기존 계정의 Google 연결, 관리자 계정 생성에는 동의가 필요하지 않습니다. 동의 시각은 서버가 한국 시간으로 기록합니다.

기존 학부모도 로그인 후 `POST /me/agreements`에 위와 같은 `agreements` 목록을 보내 현재 약관에 동의할 수 있습니다. 일부만 제출해도 되며, 이미 기록된 같은 버전의 동의 시각은 유지하고 누락된 버전만 저장합니다. 오래된 버전은 `422`로 거부합니다.

로그인·가입·Google 로그인·계정 복구 응답과 `GET /me`의 `pending_terms`에서 미동의 필수 약관을 확인할 수 있습니다. 미동의 학부모가 자녀·버스·위치·알림·채팅 등의 보호된 API를 호출하면 `403`과 `detail.code: "TERMS_REQUIRED"` 및 `detail.pending_terms`가 반환됩니다. 로그인, 약관 조회·동의, 계정 삭제 요청, 푸시 토큰 등록·해제는 동의 전에도 이용할 수 있습니다. 관리자는 동의 검사의 대상이 아닙니다.

## 학부모 계정·자녀 연결 API

모든 학부모 API는 로그인 후 발급받은 액세스 토큰을 `Authorization: Bearer <토큰>` 헤더에 포함해야 합니다. 계정 상세 정보에는 최초 생성 경로(`APP`, `GOOGLE`, `ADMIN`, `UNKNOWN`)를 포함합니다. 이메일 계정에 Google 로그인을 나중에 연결해도 최초 생성 경로는 변경되지 않으며, 기존 계정은 `UNKNOWN`으로 마이그레이션됩니다.

| Method | Path | Description |
|---|---|---|
| `PUT` | `/me/password` | 현재 비밀번호를 검증한 뒤 새 비밀번호로 변경 |
| `POST` | `/me/child-requests` | 자녀 연결 요청 |
| `GET` | `/me/child-requests` | 내가 제출한 자녀 연결 요청과 처리 상태(`PENDING`, `APPROVED`, `REJECTED`), 거절 사유 조회 |
| `DELETE` | `/me/child-requests/{request_id}` | 처리 전 요청 취소 |
| `GET` | `/me/children` | 내 계정에 연결된 자녀 목록 |
| `DELETE` | `/me/children/{student_id}` | 해당 자녀와 내 계정의 연결 해제 (성공 시 `204`, 내 자녀가 아니면 `404`) |
| `GET` | `/me/buses` | 내 자녀에게 배정된 버스 목록 |
| `GET` | `/me/bus-status` | 내 자녀 버스의 운행 상태 |

비밀번호 변경 요청은 `{"current_password":"현재 비밀번호","new_password":"새 비밀번호"}` 형식입니다. 새 비밀번호는 가입과 동일하게 4자 이상, 영문 대문자와 특수문자를 포함해야 합니다. 현재 비밀번호가 틀리면 `401`을 반환합니다.

연결 해제는 보호자-자녀 관계만 제거하며, 학생 정보와 다른 보호자의 연결 및 요청 처리 이력은 유지합니다. 관리자는 웹의 **연결 요청** 화면(`/web/child-requests`)에서 요청을 승인·거절합니다.

## 결석 신청 API

학부모가 결석을 신청하면 **바로 결석으로 적용**됩니다. 관리자 확인·반려 절차는 없으며, 관리자 웹 **출결 관리** 화면과 기사 앱 출결 확인에서 결석과 사유·첨부를 볼 수 있습니다. 결석 신청이 들어오면 관리자에게 알림이 갑니다.

| Method | Path | Description |
|---|---|---|
| `GET` | `/me/children/{student_id}/attendance?date=YYYY-MM-DD` | 해당 날짜 결석 여부·사유 (기록이 없으면 `is_absent: false`) |
| `PUT` | `/me/children/{student_id}/attendance` | 하루 결석 신청·취소 (`date`, `is_absent`, `reason_type`, `reason_memo`) |
| `PUT` | `/me/children/{student_id}/attendances/range` | 기간 결석 신청·취소 (`from`, `to`, `is_absent`, `reason_type`, `reason_memo`) |
| `GET` | `/me/children/{student_id}/attendances?from=YYYY-MM-DD&to=YYYY-MM-DD` | 날짜 범위 출결 조회 |
| `GET` | `/me/children/{student_id}/absence-limit?date=YYYY-MM-DD` | 그 달의 결석 한도·사용 횟수·남은 횟수(`limit`, `used`, `remaining`, `can_request`) |
| `POST` | `/me/attendances/{attendance_id}/files` | 결석 사유 첨부 업로드 (`file`, JPG·PNG·PDF, 5MB 이하, 결석 1건당 3개까지) |
| `GET` | `/me/attendances/{attendance_id}/files` | 첨부 목록 |
| `GET` / `DELETE` | `/me/attendances/{attendance_id}/files/{file_id}` | 첨부 내려받기 / 삭제 |
| `POST` | `/me/trips/{trip_id}/students/{student_id}/confirmations` | 보호자가 자녀의 승차·하차를 직접 확인 (`event_type`: `BOARDING`, `ALIGHTING`) |

사유(`reason_type`)는 `SICK`(질병), `FIELD_TRIP`(현장체험), `FAMILY`(가족 사유), `OTHER`(기타) 중 하나이고, `reason_memo`에 짧은 설명을 적을 수 있습니다.

| 규칙 | 내용 |
|---|---|
| 주말 | 토·일은 통학버스 운행이 없어 결석 신청을 받지 않음(`422`). 기간 신청에서는 주말을 건너뜀 |
| 마감 | 출발 예정 시각 30분 전까지 신청·취소 가능(`ATTENDANCE_DEADLINE_MINUTES`). 지난 날짜와 운행이 시작된 날은 바꿀 수 없음 |
| 한 달 한도 | 자녀 한 명당 한 달 4번(`MONTHLY_ABSENCE_LIMIT`). 넘으면 `409`와 "기관에 연락" 안내 |
| 첨부 보관 | 14일 후 자동 삭제(`ATTENDANCE_FILE_RETENTION_DAYS`) |

관리자용 API

| Method | Path | Description |
|---|---|---|
| `GET` | `/web/attendances?date=YYYY-MM-DD` | 날짜별 결석 목록 |
| `GET` | `/web/buses/attendance/calendar?year=&month=` | 월별 결석을 날짜·버스별로 조회 (출결 관리 달력) |
| `GET` | `/web/buses/attendance/{attendance_id}` | 결석 상세 (사유·첨부) |
| `GET` | `/web/attendances/{attendance_id}/files`, `/web/attendances/{attendance_id}/files/{file_id}` | 결석 첨부 목록·내려받기 |

## 출발 예정 시각 및 미출발 알림

기사 앱에서는 **배정된 버스** 카드에 오늘 출발 예정 시각을 표시하고, 관리자는 웹의 **버스·배정** 화면에서 운행 날짜별 출발 예정 시각을 등록·수정할 수 있습니다. 보호자 홈의 버스 정보에도 예정 시각이 표시됩니다. 운행을 시작할 때 시간표 ID를 함께 전송하며, 예정 시각부터 5분이 지나도 출발이 확인되지 않으면 해당 버스의 보호자와 전체 관리자(기사)에게 `NOT_STARTED` 운행 알림과 푸시를 한 번 발송합니다.

도착(종점) 지연 알림은 교통 체증으로 자주 울릴 수 있어 두지 않으며, 보호자는 운행 시작·종료 알림으로 운행 상황을 확인합니다.

| Method | Path | Description |
|---|---|---|
| `GET` | `/trip-schedules?service_date=YYYY-MM-DD` | 날짜별 출발 예정 시각 조회 |
| `POST` | `/trip-schedules` | 출발 예정 시각 등록 |
| `PUT` | `/trip-schedules/{bus_id}` | 출발 예정 시각 생성·수정 (`service_date`, `start_time`). 운행 시작 후에는 수정 불가 |

## 운행·승차 기록과 미하차 확인 종료

| Method | Path | Description |
|---|---|---|
| `POST` | `/trips` | 운행 시작 |
| `GET` | `/trips/current` | 로그인한 기사의 진행 중 운행 |
| `GET` | `/trips/{trip_id}/boarding-map` | 탑승 지도 (배정 학생과 위치) |
| `POST` | `/trips/{trip_id}/students/{student_id}/boarded` | 정류장에서 '승차 완료'를 누르면 그 학생의 승차 시각 기록 |
| `POST` | `/trips/{trip_id}/boarding-photo` | 승차 완료 사진 → 승차 인원 |
| `POST` | `/trips/{trip_id}/dropoff-photo` | 종점 사진 → 잔류 인원·미하차 판정 |
| `POST` | `/trips/{trip_id}/confirm` | 안전 확인 후 운행 종료 |
| `DELETE` | `/trips/{trip_id}` | 시작 직후 운행 취소 |

기사가 기록한 승차 시각과 종점 하차 시각은 학부모 앱 홈의 **오늘 승하차**와 승하차 기록 달력에 표시됩니다. 승차가 기록된 날은 결석으로 바꿀 수 없습니다.

운행 시작 직후 취소할 때는 `DELETE /trips/{trip_id}`를 호출합니다. 로그인한 기사의 운행이어야 하며, 사진 처리나 이벤트 기록이 시작된 운행은 취소할 수 없습니다.

미하차 의심(`MISSED`) 운행을 종료할 때는 `POST /trips/{trip_id}/confirm`에 차량 내부 안전 확인(`safety_checked: true`, 시뮬레이션 운행은 `simulation_mode: true`)과 함께 확인 사유 `note`(앱은 `reason`으로 전송해도 동일하게 처리)를 보내야 합니다. 열린 경고는 이 사유와 함께 해결 처리되며, `note`가 없으면 `409`를 반환합니다.

## 자녀 통학 위치 API

자녀(students)에 도로명 주소와 WGS84 위도·경도(소수점 7자리)를 저장합니다. 주소만 보내면 서버가 네이버 클라우드 플랫폼 Geocoding API로 좌표를 조회하고, 네이버 검색 API의 지역 검색 결과도 주소 후보에 함께 포함합니다. Geocoding API에서 좌표를 찾지 못하거나 사용할 수 없을 때는 검색 API 결과 중 입력한 도로명/지번 주소와 정확히 일치하는 결과를 좌표 조회에 사용할 수 있습니다. 지도에서 위치를 보정한 경우에는 주소와 보정한 `latitude`, `longitude`를 함께 보내면 해당 좌표를 사용합니다.

주소와 좌표는 Fernet 인증 암호화로 DB에 암호문으로 저장되고, 본인 또는 관리자 권한 API 응답에서만 복호화됩니다. 서버 환경변수 `LOCATION_ENCRYPTION_KEY`에는 아래 명령으로 생성한 키를 설정하세요. 키를 잃어버리면 저장된 위치를 복구할 수 없으므로 DB 백업과 별도로 안전하게 보관해야 합니다. 키가 없거나 형식이 잘못되면 서버 시작이 중단됩니다.

```
python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
```

네이버 API 키는 모두 서버 환경변수로 관리하고 클라이언트에 전달하지 않습니다.

| Method | Path | Description |
|---|---|---|
| `GET` | `/me/location/search?address=` | 주소 자동완성 후보 목록(최대 5개, 2자 이상). 항목: `address`, `road_address`, `jibun_address`, `latitude`, `longitude` |
| `GET` | `/me/children/{student_id}/location` | 내 자녀의 주소와 좌표 |
| `PUT` | `/me/children/{student_id}/location` | 자녀 주소 저장/수정 및 좌표 지오코딩 또는 직접 보정 |
| `DELETE` | `/me/children/{student_id}/location` | 자녀 주소와 좌표 삭제 |
| `GET` | `/web/students/{student_id}/location` | 관리자 전용 자녀 위치 조회 |

`PUT /me/children/{student_id}/location` 요청 예시:

```json
{"address": "서울특별시 중구 세종대로 110"}
```

지도에서 보정한 좌표를 함께 전달할 수도 있습니다:

```json
{"address": "서울특별시 중구 세종대로 110", "latitude": 37.5665, "longitude": 126.9780}
```

주소만 전달할 때 좌표를 찾지 못하면 `422`를 반환하므로 도로명 주소를 입력하세요. 좌표는 위도와 경도를 모두 보내야 합니다.

관리자 전용 API 외에는 다른 사용자의 위치를 반환하지 않습니다. 서버 시작 시 `students`에 `address_encrypted`, `latitude_encrypted`, `longitude_encrypted` 컬럼을 추가하고, 위치가 없는 자녀에게 연결된 첫 보호자(`guardians.id` 최소)의 기존 `users` 암호문 좌표·주소를 복사한 뒤 `users`의 `latitude`, `longitude`, `latitude_encrypted`, `longitude_encrypted` 컬럼을 삭제합니다. 삭제는 되돌릴 수 없으므로 예전 DB에서 처음 실행하기 전에 백업하세요. `users.address_encrypted`는 남아 있지만 더 이상 사용하지 않습니다.

기사 앱의 탑승 지도는 로그인한 기사가 본인 운행에 대해 `GET /trips/{trip_id}/boarding-map`을 호출합니다. 응답은 해당 버스 배정 학생과 연결된 자녀 위치를 포함하며, 위치가 없는 학생은 `location`이 `null`입니다. 다른 기사의 운행 ID를 지정하면 `404`를 반환합니다.

## 알림과 FCM 푸시

미하차 긴급 경고와 운행 시작·종료·미출발, 결석 신청 알림은 알림 내역(`notifications`)에 저장되고 FCM 푸시로도 발송됩니다. 관리자 웹은 SSE(`/stream/events`)로 새로고침 없이 경고를 받습니다. 앱은 로그인 후 FCM 토큰을 등록하며 로그아웃하면 서버에서 토큰을 해제합니다.

서버에는 `firebase-admin`을 설치하고, 앱의 Firebase 프로젝트(Android는 앱의 `android/app/google-services.json`에 지정된 프로젝트)와 같은 프로젝트의 서비스 계정 JSON 파일을 사용하세요. 경로는 `FIREBASE_SERVICE_ACCOUNT_FILE` 또는 `GOOGLE_APPLICATION_CREDENTIALS` 환경변수로 **반드시** 지정합니다. 서비스 계정 파일은 저장소에 넣지 말고 비밀 파일로 관리해야 합니다. FCM 발송이 실패해도 알림 내역 저장은 유지되며 서버 로그에 원인이 기록됩니다. 설정 상태는 `GET /health`의 `push` 항목에서 확인합니다.

토큰은 기기별 `push_tokens` 테이블에 저장하며, 기존 `users.push_token` 값도 전송 대상으로 유지합니다. 한 계정의 여러 기기에서 알림을 받을 수 있고 같은 기기의 토큰이 다른 계정에 등록되면 해당 계정으로 이동합니다. 로그아웃은 `DELETE /me/push-token`에 `{"push_token":"<현재 기기의 FCM 토큰>"}`을 보내 해당 기기만 해제합니다. 서버의 `FCM_ANDROID_CHANNEL_ID`와 앱의 `safety_alerts` 알림 채널 ID가 같아야 합니다.

| Method | Path | Description |
|---|---|---|
| `PUT` | `/me/push-token` | 로그인한 기기의 FCM 토큰 등록 |
| `DELETE` | `/me/push-token` | 로그인한 기기의 FCM 토큰 해제 |
| `GET` | `/me/notifications` | 내 알림 목록 |
| `POST` | `/me/notifications/{notification_id}/read` | 알림 읽음 |
| `POST` | `/me/notifications/read-all` | 모두 읽음 |

Android 13 이상에서는 앱의 알림 권한을 허용해야 합니다. iOS에서는 Firebase 프로젝트에 APNs 인증 키를 등록하고 앱의 iOS Firebase 설정 파일을 추가해야 푸시를 받을 수 있습니다.

## 계정 삭제 유예 API

학부모가 현재 비밀번호 또는 연결된 Google 계정으로 재인증해 삭제를 요청하면 30일 동안 삭제를 유예한 뒤, 서버 백그라운드 작업이 계정 및 계정 소유의 보호자 연결, 자녀 요청, 소셜 계정, 알림과 주소 정보를 실제 삭제합니다. 요청 직후 앱에서 로그아웃됩니다. 유예 중 로그인하면 삭제 예정일까지 남은 일수를 확인할 수 있으며, 재인증해 삭제를 취소하거나 로그아웃할 수 있습니다. 유예 기간에는 일반 API 접근이 차단됩니다. 관리자는 이 API로 삭제할 수 없습니다.

| Method | Path | Description |
|---|---|---|
| `POST` | `/me/account-deletion` | `current_password` 또는 연결된 Google 계정의 `google_id_token`으로 재인증 후 학부모 계정 삭제 예약 (응답에 요청 시각·삭제 예정 시각 포함, `202`) |
| `POST` | `/auth/account-deletion/status` | 이메일과 비밀번호 또는 Google ID 토큰으로 삭제 유예 상태와 남은 일수 확인 |
| `POST` | `/auth/account-deletion/cancel` | 같은 방식으로 재인증 후 유예 기간 내 삭제 예약 취소 및 새 액세스 토큰 발급 |

삭제 예약 요청 예시:

```json
{"current_password": "<password>"}
```

상태·취소 요청 예시 (비밀번호 계정):

```json
{"email": "parent@example.com", "password": "<password>"}
```

구글 계정은 `password` 대신 검증된 `google_id_token`을 보내면 됩니다.

## AI 연계: LLM 요약 · Agent 경고 판단 · RAG 대응 수칙 · 챗봇 (Gemini 무료 API)

국비교육 수업 과정에서 배운 AI 서비스 구조(실제 AI·목업 전환 스위치, mock/real 함수 분리, 응답 정규화, 실패 시 폴백)를 바탕으로 만들었고, LLM은 Google Gemini 무료 API를 씁니다. `GEMINI_API_KEY`가 없으면 모든 기능이 mock(템플릿·글자 매칭)으로 동작하므로 키 없이도 서버가 정상 동작합니다.

| 기능 | 파일 | 동작 |
|---|---|---|
| LLM 요약 | `services/llm_service.py` | 경고 생성 시 템플릿 요약을 저장하고, 응답 후 백그라운드에서 Gemini 문장(감지 위치·확인할 곳)을 덧붙여 `alert.llm_summary` 갱신 + SSE 전송. 첫 줄(인원 수)은 서버가 고정해 LLM이 숫자를 바꿀 수 없음 |
| RAG 대응 수칙 | `services/rag_service.py`, `routers/rag.py`, `knowledge/` (.pdf) | 법령 PDF·기관 안전 매뉴얼 PDF·대응 수칙·앱 안내 PDF를 LangChain(PyPDFLoader·TextSplitter) + Chroma + Gemini 임베딩으로 검색해 근거(파일·쪽 번호)와 함께 상황별 해결 방법 중심으로 답변 |
| Agent 경고 판단 | `services/agent_service.py` | `judge()` 결과에 사진 밝기를 더해 최종 등급·재촬영 요청·기사 안내문 결정. 등급은 올리기만 함(어두운 종점 사진은 '정상' 대신 '확인 필요') |
| 챗봇 | `services/chat_service.py`, `routers/chat.py` | 같은 지식 문서로 여러 턴 대화, 사용자 상황(진행 중 경고·오늘 결석) 반영, 규정 반복 대신 상황별 해결 방법과 기관 연락처(`INSTITUTION_PHONE`) 안내, '아이가 안 내렸다' 같은 급한 표현에는 119·즉시 확인 안내를 고정으로 먼저 붙임 |
| 공용 클라이언트 | `services/gemini_client.py` | `google-genai` SDK 호출, JSON 응답 파싱, 임베딩 |

| Method | Path | Description |
|---|---|---|
| `GET` | `/chat/hello` | 채팅 화면 첫 인사 `{reply, suggestions}` (역할별) |
| `POST` | `/chat` | `{"message": "...", "history": [{"role": "user"\|"bot", "text": "..."}], "alert_id": 12}` → `{reply, suggestions, sources, mode}`. history는 앱이 보관해 매번 보냄(서버 저장 안 함). `/rag/ask`와 분당 한도 공유 |
| `POST` | `/rag/ask` | `{"question": "...", "alert_id": 12}` → `{"answer", "sources", "mode"}`. 관리자·학부모 사용(학부모는 내 아이 버스 긴급 경고만). `question` 없이 `alert_id`만 보내면 경고 등급에 맞는 대응 수칙을 답함. 사용자당 분당 10회 |

`POST /trips/{id}/dropoff-photo` 응답에는 `guidance`(기사 행동 안내), `retake_recommended`, `agent_reasons`가, `POST /trips/{id}/boarding-photo` 응답에는 `photo_dark`, `guidance`가 포함됩니다. `GET /health`의 `ai` 항목에서 AI 설정 상태를 확인할 수 있습니다.

`.env` 설정:

```
GEMINI_API_KEY=발급받은_키           # Google AI Studio. 저장소에 올리지 말 것
GEMINI_MODEL=gemini-3.5-flash-lite   # 무료 등급 모델
GEMINI_EMBED_MODEL=gemini-embedding-2
GEMINI_TIMEOUT_SEC=20
LLM_ENABLED=true
LLM_SEND_IMAGE=false                 # true면 종점 사진도 Gemini에 보냄 (무료 등급은 학습에 쓰일 수 있어 실제 아동 사진에는 false)
RAG_ENABLED=true
CHAT_ENABLED=true                    # false면 챗봇이 문서 발췌로만 답함
AGENT_LLM_GUIDANCE=false             # true면 기사 안내문을 Gemini가 대응 수칙 근거로 작성
AGENT_ESCALATE_DARK=true
DARK_BRIGHTNESS_THRESHOLD=60
INSTITUTION_PHONE=010-0000-0000      # 시연용 임시 번호
```

### 지식 문서 (`knowledge/`) — LangChain + Chroma, PDF 전용

```
PDF → PyPDFLoader(쪽 단위) → RecursiveCharacterTextSplitter(700자, 겹침 100)
    → Gemini 임베딩(gemini-embedding-2, 768차원) → Chroma(chroma_db/, 코사인)
질문 → Chroma 유사도 검색 상위 3~4개 → 그 조각만 Gemini 에 근거로 전달 → 출처(파일명 p.쪽 · 조문) 표시
```

| 문서 | 자르는 기준 (우선순위) | 출처 표시 |
|---|---|---|
| 법령 `.pdf` | `제○조(…)` 조문 앞 | `도로교통법.pdf p.12` · `제53조(…)` |
| 매뉴얼 `.pdf` | `❑`·`□`·`■` 큰 제목, `❍`·`○` 작은 제목 앞 → 문단 → 줄 | `표준매뉴얼.pdf p.3` · `하차 시` |

- **PDF 만 읽습니다.** `.md`·`.hwp`·`.docx`는 PDF 로 저장해서 넣으세요. `_`로 시작하는 파일·폴더는 읽지 않습니다.
- 기존 md 문서(`knowledge/_md_원본/`)는 `python scripts/md_to_pdf.py`로 PDF 로 바꿔 둡니다 (`## 소제목` → `■ 소제목`). md 를 고쳤으면 이 명령을 다시 실행하세요.
- 법령 PDF: 국가법령정보센터(law.go.kr)에서 법령을 열고 **저장 → PDF**. 필요한 조문만 선택해 저장하면 첫 임베딩이 빠릅니다. 스캔 이미지 PDF는 OCR 후 넣어야 합니다.
- 조각 id = 내용 해시라서, 문서를 추가·수정하면 다음 검색 때 **바뀐 조각만** 새로 임베딩하고 없어진 조각은 Chroma 에서 지웁니다. 처음부터 다시 만들려면 `chroma_db/` 폴더를 지우면 됩니다.
- API 키가 없거나 한도 초과(429)로 실패하면 같은 PDF 조각에서 글자 매칭 검색으로 대체합니다 (`mode: mock-fallback`).
- `02_미하차_대응수칙.pdf`(원본 `_md_원본/02_미하차_대응수칙.md`)는 공식 매뉴얼 근거와 서비스 운영 규칙을 항목마다 `[근거: …]`로 구분합니다. 기관 자체 매뉴얼이 있으면 그 PDF를 넣고, 충돌하는 항목은 기관 매뉴얼에 맞춰 고치세요.
