# 🔑 SNS API 발급 가이드

실시간 트렌드 수집을 위한 API 키 발급 방법을 안내합니다.

---

## 📺 YouTube Data API 발급 (무료)

### **무료 할당량**
- 하루 10,000 쿼리 유닛 (약 100-200회 검색 가능)
- **완전 무료** (신용카드 등록 필요하지만 과금 없음)

### **발급 방법**

#### Step 1: Google Cloud Console 접속
1. https://console.cloud.google.com 접속
2. Google 계정으로 로그인

#### Step 2: 프로젝트 생성
1. 상단 프로젝트 드롭다운 클릭
2. "새 프로젝트" 선택
3. 프로젝트 이름 입력 (예: "릴스-트렌드-수집")
4. "만들기" 클릭

#### Step 3: YouTube Data API 활성화
1. 왼쪽 메뉴 → "API 및 서비스" → "라이브러리"
2. 검색창에 "YouTube Data API v3" 입력
3. 첫 번째 결과 클릭
4. "사용" 버튼 클릭

#### Step 4: API 키 생성
1. 왼쪽 메뉴 → "API 및 서비스" → "사용자 인증 정보"
2. 상단 "+ 사용자 인증 정보 만들기" 클릭
3. "API 키" 선택
4. 키가 생성되면 **복사해서 안전한 곳에 저장**

#### Step 5: API 키 제한 (선택사항, 보안 강화)
1. 생성된 키 옆 편집 아이콘 클릭
2. "API 제한사항" → "키 제한"
3. "YouTube Data API v3"만 선택
4. 저장

### **완성!**
```
API Key 예시: AIzaSyA1234567890abcdefghijklmnopqrstuv
```

---

## 🐦 Twitter/X API 발급

### **주의사항**
- **기본 플랜 (무료)**: 제한적 (월 500개 트윗만 검색 가능)
- **Basic 플랜 ($100/월)**: 실용적 사용 가능
- **Free tier만 쓸 거면 YouTube만 써도 충분!**

### **무료 플랜 발급 방법**

#### Step 1: Developer Portal 접속
1. https://developer.twitter.com 접속
2. Twitter/X 계정으로 로그인

#### Step 2: 앱 생성
1. "Dashboard" → "Create Project" 클릭
2. 프로젝트 정보 입력:
   - Project name: "Reels Trend Collector"
   - Use case: "Making a bot"
   - Description: "Collecting viral trends for marketing"

#### Step 3: 앱 설정
1. App name: "TrendBot"
2. Keys and tokens 화면에서 API Key & Secret 저장
3. **Bearer Token** 복사 (이게 중요!)

#### Step 4: 권한 설정
1. App settings → User authentication settings
2. App permissions: "Read"만 선택
3. 저장

### **완성!**
```
Bearer Token 예시: AAAAAAAAAAAAAAAAAAAAABcde...
```

### **무료 제한**
```
Free tier:
- 월 500 트윗 검색
- 실시간 검색 불가
- 기본 필터만 가능

→ 테스트용으로는 OK
→ 본격 사용은 Basic ($100/월) 필요
```

---

## 💡 어떤 API를 써야 할까?

### **추천 조합**

#### **1단계: 기본 모드 (무료)**
```
✅ Anthropic API만 (웹 검색)
비용: $5 무료 크레딧
장점: 즉시 시작, 설정 간단
단점: 실시간성 떨어짐
```

#### **2단계: YouTube 연동 (거의 무료)**
```
✅ Anthropic API
✅ YouTube Data API (무료)
비용: Anthropic $5 크레딧
장점: 실제 쇼츠 데이터
단점: Twitter는 안 됨
```

#### **3단계: 풀 연동 (유료)**
```
✅ Anthropic API
✅ YouTube Data API (무료)
✅ Twitter API (Basic $100/월)
비용: Anthropic + Twitter $100
장점: 완벽한 실시간 트렌드
단점: 비용 발생
```

### **실전 추천**
```
처음 시작: 1단계 (Anthropic만)
         ↓
괜찮으면: 2단계 (YouTube 추가)
         ↓
본격적: 3단계 (Twitter도 추가)
```

---

## 🔒 API 키 보안

### **절대 하지 말 것**
- ❌ GitHub 코드에 직접 쓰기
- ❌ 공개 채팅에 붙여넣기
- ❌ 스크린샷 공유

### **안전하게 사용하기**
- ✅ Streamlit Secrets에 저장
- ✅ 환경변수(.env) 사용
- ✅ 정기적으로 키 교체

---

## 📊 비용 비교

| API | 무료 할당량 | 유료 시 비용 |
|-----|------------|------------|
| Anthropic | $5 크레딧 | 사용량 기반 (~$0.1/요청) |
| YouTube | 10,000 유닛/일 | 무료 (제한 충분) |
| Twitter Free | 500 트윗/월 | 제한적 |
| Twitter Basic | - | $100/월 |

### **현실적 비용 (월간)**
```
기본 모드 (Anthropic만):
- 월 20회 실행 → $2

YouTube 연동:
- 월 20회 실행 → $2 (YouTube 무료)

Twitter 연동:
- 월 20회 실행 → $102 (Twitter $100)
```

---

## 🎯 결론

### **처음 시작한다면?**
→ **Anthropic API만** 사용하세요!
- 가장 간단
- 충분히 작동
- 나중에 업그레이드 가능

### **본격적으로 쓴다면?**
→ **YouTube API 추가**
- 무료로 실시간 쇼츠 수집
- 확실히 더 정확한 트렌드

### **예산이 있다면?**
→ **Twitter API까지**
- 완벽한 실시간 모니터링
- 하지만 $100/월은 부담될 수 있음

---

## ❓ FAQ

**Q: YouTube API 신용카드 등록해야 하나요?**
A: 네, 등록 필요하지만 무료 할당량 내에서는 과금 안 됩니다.

**Q: Twitter 무료로는 못 쓰나요?**
A: 쓸 수는 있지만 월 500개 제한이라 실용성이 떨어져요.

**Q: API 없이 못 쓰나요?**
A: Anthropic API만으로도 충분히 작동합니다! (웹 검색 사용)

**Q: TikTok API는 없나요?**
A: TikTok은 공식 API가 거의 불가능합니다. 웹 검색으로 대체해요.

---

**도움이 필요하면 언제든 물어보세요! 🙌**
