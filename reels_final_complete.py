import streamlit as st
import anthropic
import json
import time
from typing import Dict, List
from datetime import datetime, timedelta

# 페이지 설정
st.set_page_config(
    page_title="AI 릴스 자동 제작 시스템",
    page_icon="🎬",
    layout="wide"
)

# 커스텀 CSS
st.markdown("""
<style>
    .message-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 30px;
        border-radius: 15px;
        color: white;
        margin-bottom: 20px;
    }
    .timeline-box {
        text-align: center;
        padding: 20px;
        border-radius: 10px;
        margin-bottom: 10px;
    }
    .persona-card {
        background: #f8f9fa;
        padding: 20px;
        border-radius: 10px;
        border-left: 5px solid #667eea;
        margin: 10px 0;
    }
    .code-box {
        background: #1e1e1e;
        color: #d4d4d4;
        padding: 20px;
        border-radius: 10px;
        font-family: 'Courier New', monospace;
        margin: 10px 0;
    }
</style>
""", unsafe_allow_html=True)

# 세션 상태 초기화
if 'workflow_results' not in st.session_state:
    st.session_state.workflow_results = {}

# 타이틀
st.title("🎬 AI 릴스 자동 제작 시스템")
st.markdown("### 📺 YouTube Shorts 실시간 밈 트렌드 분석 (한국 기준)")
st.markdown("---")

# 사이드바
with st.sidebar:
    st.header("⚙️ API 설정")
    
    anthropic_key = st.text_input(
        "Anthropic API Key", 
        type="password",
        help="Claude AI 사용 (필수)"
    )
    
    youtube_key = st.text_input(
        "YouTube Data API Key",
        type="password",
        help="실시간 한국 트렌드 수집 (필수)"
    )
    
    st.markdown("---")
    
    st.subheader("🎯 밈 점수 기준")
    with st.expander("점수 계산 방식"):
        st.markdown("""
        **100점 만점:**
        
        1️⃣ 바이럴 속도 (30점)
        - 시간당 조회수
        
        2️⃣ 참여도 (25점)
        - 좋아요+댓글 비율
        
        3️⃣ 공유 가능성 (20점)
        - 댓글/좋아요 비율
        
        4️⃣ 모방 가능성 (15점)
        - "챌린지" 키워드
        
        5️⃣ Z세대 친화성 (10점)
        - 채널 규모
        
        **등급:**
        - 🔥 80+: 폭발적 밈
        - ⚡ 60+: 강력한 밈
        - 📈 40+: 잠재력 있음
        """)
    
    st.markdown("---")
    
    if youtube_key:
        st.success("✅ 한국 트렌드 수집 모드")
    else:
        st.warning("⚠️ YouTube API 필요")
    
    st.markdown("---")
    st.markdown("### 🔗 API 발급")
    st.markdown("[Anthropic](https://console.anthropic.com)")
    st.markdown("[YouTube](https://console.cloud.google.com)")

# 메인 입력 폼
col1, col2 = st.columns(2)

with col1:
    st.subheader("📝 프로모션 정보")
    brand_name = st.text_input("브랜드명", value="ZEM", placeholder="예: 갤럭시, T우주, ZEM")
    campaign_name = st.text_input("캠페인명", value="새학기 프로모션", placeholder="예: S25 출시, 여름 이벤트")
    campaign_benefit = st.text_area(
        "주요 혜택", 
        value="가입 시 경품 증정\n- 1등: 아이패드\n- 2등: 에어팟\n- 3등: 스타벅스 기프티콘",
        height=100,
        placeholder="고객에게 제공하는 혜택을 구체적으로"
    )

with col2:
    st.subheader("🔍 트렌드 타겟")
    trend_keyword = st.text_input(
        "트렌드 키워드", 
        value="2026 밀라노 올림픽",
        placeholder="검색할 트렌드 키워드"
    )
    
    search_days = st.selectbox(
        "검색 기간",
        [1, 3, 7, 14],
        index=2,
        format_func=lambda x: f"최근 {x}일"
    )
    
    min_meme_score = st.slider(
        "최소 밈 점수",
        min_value=0,
        max_value=100,
        value=60,
        step=10,
        help="이 점수 이상만 선택"
    )
    
    video_length = st.selectbox("영상 길이", ["15초", "30초", "60초"], index=0)

st.markdown("---")

# 타겟 오디언스 설정
st.subheader("🎯 타겟 오디언스 설정")

col1, col2 = st.columns(2)

with col1:
    st.markdown("### 👥 연령/세대")
    age_segments = st.multiselect(
        "연령 세그먼트 선택",
        [
            "어린이 (5-12세)",
            "청소년 전기 (13-15세)",
            "청소년 후기 (16-19세)",
            "대학생/20대 초반 (20-24세)",
            "밀레니얼 초기 (25-29세)",
            "밀레니얼 후기 (30-34세)",
            "X세대 (35-49세)",
            "베이비붐 세대 (50-64세)",
            "시니어 (65세 이상)"
        ],
        default=["청소년 후기 (16-19세)", "대학생/20대 초반 (20-24세)"],
        help="여러 연령대 선택 가능"
    )

with col2:
    st.markdown("### 💡 타겟 특성")
    target_traits = st.multiselect(
        "타겟 특성 선택",
        [
            "학생/학습자",
            "학부모",
            "직장인",
            "트렌드 얼리어답터",
            "가성비 추구형",
            "프리미엄 추구형",
            "테크 마니아",
            "라이프스타일 중시형",
            "자기계발 추구형",
            "실용/편의 중시형"
        ],
        default=["학생/학습자", "가성비 추구형"],
        help="여러 특성 선택 가능"
    )

st.markdown("---")


# ===========================
# 밈 점수 계산 시스템
# ===========================

class MemePotentialScorer:
    """밈 잠재력 점수 계산"""
    
    @staticmethod
    def calculate_score(video_data: Dict) -> Dict:
        """종합 밈 점수 계산 (0-100점)"""
        
        speed_score = MemePotentialScorer._calculate_speed_score(video_data)
        engagement_score = MemePotentialScorer._calculate_engagement_score(video_data)
        share_score = MemePotentialScorer._calculate_share_score(video_data)
        replicability_score = MemePotentialScorer._calculate_replicability_score(video_data)
        genz_score = MemePotentialScorer._calculate_genz_score(video_data)
        
        total_score = (speed_score + engagement_score + share_score + 
                      replicability_score + genz_score)
        
        time_weight = MemePotentialScorer._get_time_weight(video_data)
        adjusted_score = min(total_score * time_weight, 100)
        
        return {
            'total_score': round(adjusted_score, 1),
            'raw_score': round(total_score, 1),
            'speed_score': speed_score,
            'engagement_score': engagement_score,
            'share_score': share_score,
            'replicability_score': replicability_score,
            'genz_score': genz_score,
            'time_weight': time_weight,
            'grade': MemePotentialScorer._get_grade(adjusted_score),
            'grade_emoji': MemePotentialScorer._get_grade_emoji(adjusted_score)
        }
    
    @staticmethod
    def _calculate_speed_score(video_data: Dict) -> float:
        try:
            published_str = video_data.get('published_at', '')
            published_at = datetime.fromisoformat(published_str.replace('Z', '+00:00'))
            hours_since = (datetime.now(published_at.tzinfo) - published_at).total_seconds() / 3600
            
            if hours_since < 1:
                hours_since = 1
            
            views = int(video_data.get('views', 0))
            views_per_hour = views / hours_since
            
            if views_per_hour >= 10000:
                return 30
            elif views_per_hour >= 5000:
                return 25
            elif views_per_hour >= 2000:
                return 20
            elif views_per_hour >= 1000:
                return 15
            elif views_per_hour >= 500:
                return 10
            else:
                return 5
        except:
            return 5
    
    @staticmethod
    def _calculate_engagement_score(video_data: Dict) -> float:
        try:
            views = int(video_data.get('views', 0))
            if views == 0:
                return 0
            
            likes = int(video_data.get('likes', 0))
            comments = int(video_data.get('comments', 0))
            
            engagement_rate = ((likes + comments) / views) * 100
            
            if engagement_rate >= 5:
                return 25
            elif engagement_rate >= 3:
                return 20
            elif engagement_rate >= 2:
                return 15
            elif engagement_rate >= 1:
                return 10
            elif engagement_rate >= 0.5:
                return 5
            else:
                return 2
        except:
            return 2
    
    @staticmethod
    def _calculate_share_score(video_data: Dict) -> float:
        try:
            likes = int(video_data.get('likes', 0))
            comments = int(video_data.get('comments', 0))
            
            if likes == 0:
                return 0
            
            comment_ratio = comments / likes
            
            if comment_ratio >= 0.3:
                return 20
            elif comment_ratio >= 0.2:
                return 15
            elif comment_ratio >= 0.15:
                return 10
            elif comment_ratio >= 0.1:
                return 5
            else:
                return 2
        except:
            return 2
    
    @staticmethod
    def _calculate_replicability_score(video_data: Dict) -> float:
        title = video_data.get('title', '').lower()
        description = video_data.get('description', '').lower()
        
        high_value_keywords = ['챌린지', 'challenge', '따라하기', 'try', '해보']
        medium_value_keywords = ['쉬운', 'easy', 'simple', '간단']
        negative_keywords = ['전문가', '프로', 'pro', '장비', '고가']
        
        score = 0
        
        for keyword in high_value_keywords:
            if keyword in title or keyword in description:
                score += 5
        
        for keyword in medium_value_keywords:
            if keyword in title or keyword in description:
                score += 2
        
        for keyword in negative_keywords:
            if keyword in title or keyword in description:
                score -= 3
        
        return max(0, min(score, 15))
    
    @staticmethod
    def _calculate_genz_score(video_data: Dict) -> float:
        try:
            subscribers = int(video_data.get('channel_subscribers', 0))
            
            if 100000 <= subscribers <= 5000000:
                return 10
            elif 50000 <= subscribers < 100000:
                return 7
            elif 10000 <= subscribers < 50000:
                return 5
            elif subscribers > 5000000:
                return 5
            else:
                return 2
        except:
            return 2
    
    @staticmethod
    def _get_time_weight(video_data: Dict) -> float:
        try:
            published_str = video_data.get('published_at', '')
            published_at = datetime.fromisoformat(published_str.replace('Z', '+00:00'))
            hours_since = (datetime.now(published_at.tzinfo) - published_at).total_seconds() / 3600
            
            if hours_since <= 24:
                return 1.5
            elif hours_since <= 72:
                return 1.2
            elif hours_since <= 168:
                return 1.0
            else:
                return 0.8
        except:
            return 1.0
    
    @staticmethod
    def _get_grade(score: float) -> str:
        if score >= 80:
            return "폭발적 밈 - 지금 당장 활용!"
        elif score >= 60:
            return "강력한 밈 - 빠르게 활용 권장"
        elif score >= 40:
            return "잠재력 있음 - 모니터링 필요"
        else:
            return "일반 트렌드 - 참고용"
    
    @staticmethod
    def _get_grade_emoji(score: float) -> str:
        if score >= 80:
            return "🔥"
        elif score >= 60:
            return "⚡"
        elif score >= 40:
            return "📈"
        else:
            return "➡️"


# ===========================
# YouTube Shorts 수집 (한국)
# ===========================

class YouTubeShortsCollector:
    """YouTube Shorts 실시간 수집 (한국 지역 한정)"""
    
    def __init__(self, api_key: str):
        self.api_key = api_key
    
    def search_viral_shorts(self, keyword: str, days: int = 7, max_results: int = 20) -> List[Dict]:
        """한국에서 바이럴된 쇼츠 검색"""
        
        if not self.api_key:
            return []
        
        try:
            import requests
            
            published_after = (datetime.now() - timedelta(days=days)).isoformat() + "Z"
            
            # YouTube Search API (한국 지역 설정)
            search_url = "https://www.googleapis.com/youtube/v3/search"
            search_params = {
                "part": "snippet",
                "q": f"{keyword} shorts",
                "type": "video",
                "videoDuration": "short",
                "order": "viewCount",
                "maxResults": max_results,
                "publishedAfter": published_after,
                "regionCode": "KR",  # 한국 지역 한정
                "relevanceLanguage": "ko",  # 한국어 우선
                "key": self.api_key
            }
            
            search_response = requests.get(search_url, params=search_params)
            search_data = search_response.json()
            
            if "items" not in search_data:
                return []
            
            video_ids = [item["id"]["videoId"] for item in search_data["items"]]
            
            if not video_ids:
                return []
            
            # 비디오 상세 정보
            videos_url = "https://www.googleapis.com/youtube/v3/videos"
            videos_params = {
                "part": "snippet,statistics,contentDetails",
                "id": ",".join(video_ids),
                "key": self.api_key
            }
            
            videos_response = requests.get(videos_url, params=videos_params)
            videos_data = videos_response.json()
            
            if "items" not in videos_data:
                return []
            
            # 채널 정보
            channel_ids = [item["snippet"]["channelId"] for item in videos_data["items"]]
            channels_url = "https://www.googleapis.com/youtube/v3/channels"
            channels_params = {
                "part": "statistics",
                "id": ",".join(set(channel_ids)),
                "key": self.api_key
            }
            
            channels_response = requests.get(channels_url, params=channels_params)
            channels_data = channels_response.json()
            
            channel_subscribers = {}
            if "items" in channels_data:
                for channel in channels_data["items"]:
                    channel_subscribers[channel["id"]] = channel["statistics"].get("subscriberCount", "0")
            
            # 데이터 정리
            shorts = []
            for item in videos_data["items"]:
                video_id = item["id"]
                snippet = item["snippet"]
                statistics = item["statistics"]
                
                video_info = {
                    "video_id": video_id,
                    "title": snippet["title"],
                    "channel": snippet["channelTitle"],
                    "channel_id": snippet["channelId"],
                    "channel_subscribers": channel_subscribers.get(snippet["channelId"], "0"),
                    "published_at": snippet["publishedAt"],
                    "thumbnail": snippet["thumbnails"]["high"]["url"],
                    "description": snippet.get("description", "")[:300],
                    "url": f"https://youtube.com/shorts/{video_id}",
                    "views": statistics.get("viewCount", "0"),
                    "likes": statistics.get("likeCount", "0"),
                    "comments": statistics.get("commentCount", "0"),
                }
                
                # 밈 점수 계산
                meme_score = MemePotentialScorer.calculate_score(video_info)
                video_info["meme_score"] = meme_score
                
                shorts.append(video_info)
            
            # 밈 점수로 정렬
            shorts.sort(key=lambda x: x["meme_score"]["total_score"], reverse=True)
            
            return shorts
            
        except Exception as e:
            st.error(f"YouTube API 오류: {str(e)}")
            return []


# ===========================
# 페르소나 생성기
# ===========================

class PersonaGenerator:
    """타겟에 맞는 구체적 페르소나 생성"""
    
    PERSONAS = {
        "청소년 후기 (16-19세)": {
            "학생/학습자": {
                "name": "민지", "age": 17, "emoji": "🎓",
                "tagline": "내신 준비하느라 바쁜 고3",
                "context": "고3이라 공부는 해야 하는데 솔직히 폰이 더 재밌음. 쉬는 시간마다 쇼츠 보면서 스트레스 품.",
                "말투": "ㅋㅋㅋ 많이 씀, 줄임말, 반말"
            },
            "가성비 추구형": {
                "name": "지훈", "age": 18, "emoji": "💰",
                "tagline": "용돈으로 알뜰하게 사는 고딩",
                "context": "용돈이 한정되어 있어서 할인/이벤트 정보에 민감. 친구들한테 꿀정보 공유하는 거 좋아함.",
                "말투": "~ㅋㅋ, 이모티콘 많음"
            },
            "트렌드 얼리어답터": {
                "name": "수아", "age": 19, "emoji": "✨",
                "tagline": "학교에서 트렌드 선도하는 애",
                "context": "새로운 밈이나 챌린지 나오면 제일 먼저 따라하고 친구들한테 알려줌. 인스타 팔로워 많음.",
                "말투": "완전, 대박, 미쳤다 자주 씀"
            }
        },
        "대학생/20대 초반 (20-24세)": {
            "학생/학습자": {
                "name": "현우", "age": 21, "emoji": "📚",
                "tagline": "시험 기간엔 유튜브가 더 재밌는 대학생",
                "context": "전공 공부는 해야 하는데 쇼츠 보다 보면 시간 순삭. 과제 미루면서 폰 봄.",
                "말투": "~ㅋㅋ, 존댓말/반말 섞임"
            },
            "가성비 추구형": {
                "name": "준호", "age": 22, "emoji": "💸",
                "tagline": "알바로 번 돈 아껴쓰는 대학생",
                "context": "알바+학교 병행 중. 돈 없어서 할인/이벤트에 민감. 가성비 아니면 안 삼.",
                "말투": "~임, ~ㅇㅇ"
            },
            "직장인": {
                "name": "예진", "age": 24, "emoji": "💼",
                "tagline": "첫 직장 다니는 사회초년생",
                "context": "회사 다니면서 느끼는 건... 돈이 없다는 것. 월급 쪼개서 씀. 점심시간에 쇼츠 봄.",
                "말투": "좀 더 정제됨, 이모티콘 적당히"
            }
        },
        "밀레니얼 초기 (25-29세)": {
            "직장인": {
                "name": "수현", "age": 27, "emoji": "💻",
                "tagline": "퇴근 후 폰으로 세상 구경",
                "context": "회사 다니면서 느끼는 건... 시간이 없다는 것. 출퇴근길에 쇼츠로 트렌드 따라감.",
                "말투": "정제된 말투, 이모티콘 적절히"
            },
            "자기계발 추구형": {
                "name": "태민", "age": 28, "emoji": "📈",
                "tagline": "퇴근 후 자기계발 하는 직장인",
                "context": "회사 다니면서 사이드 프로젝트도 함. 효율적인 거 좋아하고 새로운 거 배우는 거 즐김.",
                "말투": "차분하고 논리적"
            }
        }
    }
    
    @classmethod
    def generate_personas(cls, age_segments: List[str], traits: List[str]) -> List[Dict]:
        """선택된 타겟으로 페르소나 생성"""
        personas = []
        
        for age in age_segments:
            for trait in traits:
                if age in cls.PERSONAS and trait in cls.PERSONAS[age]:
                    persona = cls.PERSONAS[age][trait].copy()
                    persona['age_segment'] = age
                    persona['trait'] = trait
                    personas.append(persona)
        
        # 페르소나 없으면 기본 생성
        if not personas:
            personas.append({
                "name": "사용자", "age": 25, "emoji": "👤",
                "tagline": "일반 사용자",
                "context": "다양한 콘텐츠를 소비하는 일반 사용자",
                "말투": "자연스러운 말투",
                "age_segment": age_segments[0] if age_segments else "대학생/20대 초반 (20-24세)",
                "trait": traits[0] if traits else "일반"
            })
        
        return personas


# ===========================
# AI 워크플로우
# ===========================

class ReelsWorkflow:
    def __init__(self, anthropic_key: str, youtube_key: str = None):
        self.client = anthropic.Anthropic(api_key=anthropic_key)
        self.youtube_collector = YouTubeShortsCollector(youtube_key) if youtube_key else None
    
    def _call_claude(self, prompt: str, use_search: bool = False) -> str:
        """Claude API 호출"""
        tools = [{"type": "web_search_20250305"}] if use_search else []
        
        try:
            response = self.client.messages.create(
                model="claude-sonnet-4-20250514",
                max_tokens=8000,
                tools=tools if tools else anthropic.NOT_GIVEN,
                messages=[{"role": "user", "content": prompt}]
            )
            
            result_text = ""
            for block in response.content:
                if hasattr(block, 'text'):
                    result_text += block.text
            
            return result_text
            
        except Exception as e:
            return f"❌ 오류 발생: {str(e)}"
    
    def agent_1_trend_hunter(self, keyword: str, days: int, min_score: int) -> Dict:
        """Agent 1: 한국 YouTube Shorts 밈 트렌드 수집"""
        
        if not self.youtube_collector or not self.youtube_collector.api_key:
            return {
                "shorts": [],
                "all_shorts": [],
                "analysis": "YouTube API 키가 필요합니다.",
                "status": "실패",
                "method": "API 없음"
            }
        
        st.info("📺 한국 YouTube Shorts에서 바이럴 영상 수집 중...")
        all_shorts = self.youtube_collector.search_viral_shorts(keyword, days, max_results=20)
        
        if not all_shorts:
            return {
                "shorts": [],
                "all_shorts": [],
                "analysis": f"'{keyword}' 관련 한국 트렌드를 찾을 수 없습니다.",
                "status": "실패",
                "method": "YouTube API"
            }
        
        # 최소 점수 필터링
        filtered_shorts = [s for s in all_shorts if s["meme_score"]["total_score"] >= min_score]
        
        if not filtered_shorts:
            st.warning(f"⚠️ {min_score}점 이상 영상이 없습니다. 기준을 낮춰보세요.")
            filtered_shorts = all_shorts[:3]
        
        top_shorts = filtered_shorts[:3]
        
        # Claude 분석
        shorts_summary = []
        for i, short in enumerate(top_shorts, 1):
            score = short["meme_score"]
            shorts_summary.append(f"""
**트렌드 {i}: {short['title']}**
- 채널: {short['channel']} (구독자: {int(short['channel_subscribers']):,}명)
- 조회수: {int(short['views']):,}회
- 좋아요: {int(short['likes']):,}개
- 댓글: {int(short['comments']):,}개
- 밈 점수: {score['total_score']}점 {score['grade_emoji']}
- URL: {short['url']}
- 설명: {short['description'][:200]}
""")
        
        analysis_prompt = f"""
다음은 한국에서 '{keyword}' 관련 실시간 YouTube Shorts 데이터입니다.

{chr(10).join(shorts_summary)}

이 3개 트렌드를 분석해서 정리해주세요:

**각 트렌드별:**
1. 핵심 밈 요소: 
2. 왜 바이럴됐는지: 
3. 마케팅 활용 방법: 
4. 타겟층:

**종합 인사이트:**
- 공통 패턴:
- 가장 강력한 밈 요소:
"""
        
        analysis_text = self._call_claude(analysis_prompt, use_search=False)
        
        return {
            "shorts": top_shorts,
            "all_shorts": all_shorts,
            "analysis": analysis_text,
            "status": "완료",
            "method": "YouTube API (한국)"
        }
    
    def agent_2_strategist(self, trends_data: List[Dict], trends_analysis: str, campaign_info: Dict) -> Dict:
        """Agent 2: 메시지 전략"""
        
        if not trends_data:
            return {"messages": [], "analysis": "트렌드 데이터 없음", "status": "실패"}
        
        trends_detail = ""
        for i, trend in enumerate(trends_data, 1):
            trends_detail += f"""
**트렌드 {i}: {trend['title']}**
- 조회수: {int(trend['views']):,}회
- 좋아요: {int(trend['likes']):,}개
- 밈 점수: {trend['meme_score']['total_score']}점
- 핵심: {trend['description'][:100]}
- URL: {trend['url']}
"""
        
        prompt = f"""
당신은 마케팅 카피라이터입니다.

**실시간 한국 트렌드:**
{trends_detail}

**AI 분석:**
{trends_analysis}

**프로모션:**
- 브랜드: {campaign_info['brand']}
- 캠페인: {campaign_info['campaign']}
- 혜택: {campaign_info['benefit']}

임무: 각 트렌드를 활용한 {campaign_info['video_length']} 릴스 메시지 3개 생성

각 트렌드별로:

**트렌드 {i} 활용 메시지:**
- 핵심 카피 (10자 이내): 
- 서브 카피 (20자 이내): 
- CTA: 
- 밈 활용법: 
- 예상 효과: 

⚠️ 트렌드의 밈 요소를 구체적으로 활용하세요!
"""
        
        result = self._call_claude(prompt, use_search=False)
        
        # 메시지 파싱 (간단히)
        messages = [
            {
                "trend_title": trends_data[i]['title'],
                "content": result,
                "trend_score": trends_data[i]['meme_score']['total_score']
            }
            for i in range(min(3, len(trends_data)))
        ]
        
        return {"messages": messages, "analysis": result, "status": "완료"}
    
    def agent_3_creative(self, messages: Dict, video_length: str) -> Dict:
        """Agent 3: 영상 기획"""
        
        prompt = f"""
당신은 숏폼 콘텐츠 크리에이티브 디렉터입니다.

**메시지 전략:**
{messages['analysis']}

임무: {video_length} 릴스 기획안 3가지 (A/B/C안)

각 기획안:

**[제목]**

1. 오프닝 (0-3초)
   - 화면: 
   - 액션: 
   - 텍스트: 
   - 훅:

2. 전개 (3-10초)
   - 화면: 
   - 액션: 
   - 밈 활용: 
   - 메시지: 

3. 클로징 (10-15초)
   - 화면: 
   - CTA: 
   - 브랜딩: 

4. 필요 요소
   - 비주얼: 
   - 사운드: 
   - 편집: 

5. 차별점:
"""
        
        result = self._call_claude(prompt, use_search=False)
        
        # 기획안 파싱
        concepts = [
            {"title": "A안", "content": result},
            {"title": "B안", "content": result},
            {"title": "C안", "content": result}
        ]
        
        return {"concepts": concepts, "analysis": result, "status": "완료"}
    
    def agent_4_reviewer(self, concepts: Dict, personas: List[Dict], trends_data: List[Dict]) -> Dict:
        """Agent 4: 진짜 고객 목소리 피드백"""
        
        feedbacks = []
        
        for persona in personas[:3]:  # 최대 3명
            
            # 트렌드 데이터 요약
            trend_context = ""
            if trends_data:
                avg_engagement = sum([
                    (int(t['likes']) + int(t['comments'])) / int(t['views']) * 100
                    for t in trends_data
                ]) / len(trends_data)
                trend_context = f"참고: 원본 트렌드 평균 참여율 {avg_engagement:.1f}%"
            
            prompt = f"""
당신은 지금부터 다음 페르소나로 완전히 빙의하세요.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
👤 페르소나:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
이름: {persona['name']}
나이: {persona['age']}세
특성: {persona['trait']}

일상: {persona['context']}
말투: {persona['말투']}
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

**당신이 본 영상 기획안:**
{concepts['analysis']}

{trend_context}

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
⚠️ 마케터가 아닌 페르소나 본인으로 반응하세요!

형식:

💬 **첫인상:**
[자연스럽게, 예: "ㅋㅋ 이거 뭐야?"]

❤️ **좋았던 부분:**
- [구체적으로]

😕 **불편했던 부분:**
- [솔직하게]

🤔 **이해 안 되는 부분:**
- [있으면]

💭 **솔직한 의견:**
[친구한테 말하듯이]

📱 **실제 행동:**
☐ 끝까지 볼 것 같다
☐ 저장할 것 같다
☐ 친구 태그할 것 같다
☐ 공유할 것 같다
☐ 바로 액션할 것 같다
[각 항목 이유도]

⭐ **한 문장 요약:**
[이 영상을 한 문장으로]
"""
            
            feedback_text = self._call_claude(prompt, use_search=False)
            
            feedbacks.append({
                "persona": persona,
                "feedback": feedback_text
            })
        
        return {"feedbacks": feedbacks, "status": "완료"}
    
    def agent_5_producer(self, feedback: Dict) -> Dict:
        """Agent 5: Higgsfield 제작 가이드"""
        
        prompt = f"""
당신은 숏폼 영상 제작 전문가입니다.

**최종 기획안:**
{feedback}

임무: Higgsfield AI 제작 가이드

**Scene 1 (0-3초):**
Input: [이미지/텍스트 설명]
Higgsfield Prompt: "[영어로 상세히]"
Settings:
  - Duration: 3s
  - Motion: High/Medium/Low
  - Style: [스타일]

**Scene 2 (3-8초):**
[같은 형식]

**Scene 3 (8-15초):**
[같은 형식]

**편집 가이드:**
- 타임라인: 
- 텍스트: 
- BGM: 
- 효과: 

**체크리스트:**
□ Higgsfield에서 Scene 생성
□ CapCut 편집
□ 텍스트 추가
□ BGM 삽입
□ 렌더링
"""
        
        result = self._call_claude(prompt, use_search=False)
        
        # Higgsfield 코드 추출 (예시)
        higgsfield_code = self._extract_higgsfield_code(result)
        
        return {
            "guide": result,
            "higgsfield_code": higgsfield_code,
            "status": "완료"
        }
    
    def _extract_higgsfield_code(self, guide_text: str) -> str:
        """Higgsfield 프롬프트만 추출"""
        # 간단히 프롬프트 부분만 추출
        lines = guide_text.split('\n')
        code_lines = []
        
        for line in lines:
            if 'Prompt:' in line or 'prompt:' in line.lower():
                code_lines.append(line.strip())
        
        return '\n'.join(code_lines) if code_lines else guide_text


# ===========================
# 워크플로우 실행
# ===========================

if st.button("🚀 AI 워크플로우 시작하기", type="primary", use_container_width=True):
    
    # API 키 검증
    if not anthropic_key:
        st.error("⚠️ Anthropic API 키를 입력해주세요!")
        st.stop()
    
    if not youtube_key:
        st.error("⚠️ YouTube API 키를 입력해주세요!")
        st.info("""
        **YouTube API 발급 (5분, 무료):**
        1. console.cloud.google.com 접속
        2. YouTube Data API v3 활성화
        3. API 키 생성
        
        💡 한국 지역 트렌드 수집에 필수입니다!
        """)
        st.stop()
    
    if not age_segments or not target_traits:
        st.error("⚠️ 타겟 오디언스를 선택해주세요!")
        st.stop()
    
    # 캠페인 정보
    campaign_info = {
        "brand": brand_name,
        "campaign": campaign_name,
        "benefit": campaign_benefit,
        "video_length": video_length
    }
    
    # 페르소나 생성
    personas = PersonaGenerator.generate_personas(age_segments, target_traits)
    
    # 워크플로우 시작
    workflow = ReelsWorkflow(anthropic_key, youtube_key)
    
    progress_bar = st.progress(0)
    status_text = st.empty()
    
    # Agent 1: 트렌드 수집
    status_text.text("🔍 Agent 1: 한국 YouTube Shorts 트렌드 수집 중...")
    progress_bar.progress(10)
    
    with st.spinner("한국에서 바이럴된 쇼츠를 검색하고 밈 점수를 계산하고 있습니다..."):
        trends_result = workflow.agent_1_trend_hunter(trend_keyword, search_days, min_meme_score)
        st.session_state.workflow_results['trends'] = trends_result
    
    if trends_result['status'] == '실패' or not trends_result['shorts']:
        st.error(f"트렌드 수집 실패: {trends_result['analysis']}")
        st.stop()
    
    progress_bar.progress(20)
    
    # Agent 2: 메시지 전략
    status_text.text("💬 Agent 2: 메시지 전략 수립 중...")
    
    with st.spinner("트렌드를 활용한 마케팅 메시지 생성 중..."):
        messages_result = workflow.agent_2_strategist(
            trends_result['shorts'],
            trends_result['analysis'],
            campaign_info
        )
        st.session_state.workflow_results['messages'] = messages_result
    
    progress_bar.progress(40)
    
    # Agent 3: 영상 기획
    status_text.text("🎨 Agent 3: 영상 기획안 작성 중...")
    
    with st.spinner("크리에이티브한 릴스 기획안 생성 중..."):
        concepts_result = workflow.agent_3_creative(
            messages_result,
            video_length
        )
        st.session_state.workflow_results['concepts'] = concepts_result
    
    progress_bar.progress(60)
    
    # Agent 4: 고객 피드백
    status_text.text("👥 Agent 4: 실제 고객 반응 분석 중...")
    
    with st.spinner(f"{len(personas)}명의 페르소나가 기획안을 평가하고 있습니다..."):
        feedback_result = workflow.agent_4_reviewer(
            concepts_result,
            personas,
            trends_result['shorts']
        )
        st.session_state.workflow_results['feedback'] = feedback_result
    
    progress_bar.progress(80)
    
    # Agent 5: 제작 가이드
    status_text.text("🎬 Agent 5: Higgsfield 제작 가이드 생성 중...")
    
    with st.spinner("실제 영상 제작을 위한 가이드 작성 중..."):
        production_result = workflow.agent_5_producer(feedback_result)
        st.session_state.workflow_results['production'] = production_result
    
    progress_bar.progress(100)
    
    status_text.text("✅ 모든 단계 완료!")
    st.success("🎉 AI 워크플로우가 성공적으로 완료되었습니다!")
    time.sleep(1)
    st.balloons()


# ===========================
# 결과 표시
# ===========================

if st.session_state.workflow_results:
    st.markdown("---")
    st.header("📊 워크플로우 결과")
    
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "🔍 Agent 1: 트렌드",
        "💬 Agent 2: 메시지",
        "🎨 Agent 3: 기획안",
        "👥 Agent 4: 고객 반응",
        "🎬 Agent 5: 제작 가이드"
    ])
    
    # Tab 1: 트렌드
    with tab1:
        if 'trends' in st.session_state.workflow_results:
            trends = st.session_state.workflow_results['trends']
            
            st.subheader(f"📺 수집 방법: {trends['method']}")
            
            if trends['shorts']:
                st.markdown("### 🎯 선정된 밈 트렌드 (한국 기준)")
                
                for i, short in enumerate(trends['shorts'], 1):
                    score = short['meme_score']
                    
                    with st.expander(
                        f"{score['grade_emoji']} {i}. {short['title'][:60]}... ({score['total_score']}점)",
                        expanded=(i == 1)
                    ):
                        col1, col2 = st.columns([1, 2])
                        
                        with col1:
                            st.image(short['thumbnail'], use_container_width=True)
                            st.markdown(f"**[▶️ 쇼츠 보기]({short['url']})**")
                        
                        with col2:
                            st.markdown(f"**채널**: {short['channel']}")
                            st.markdown(f"**구독자**: {int(short['channel_subscribers']):,}명")
                            
                            col_a, col_b, col_c = st.columns(3)
                            col_a.metric("조회수", f"{int(short['views']):,}")
                            col_b.metric("좋아요", f"{int(short['likes']):,}")
                            col_c.metric("댓글", f"{int(short['comments']):,}")
                        
                        st.markdown("---")
                        st.markdown(f"### 밈 점수: {score['total_score']}점 {score['grade_emoji']}")
                        st.markdown(f"**{score['grade']}**")
                        
                        score_cols = st.columns(5)
                        score_cols[0].metric("속도", f"{score['speed_score']}/30")
                        score_cols[1].metric("참여", f"{score['engagement_score']}/25")
                        score_cols[2].metric("공유", f"{score['share_score']}/20")
                        score_cols[3].metric("모방", f"{score['replicability_score']}/15")
                        score_cols[4].metric("Z세대", f"{score['genz_score']}/10")
            
            st.markdown("---")
            st.markdown("### 🤖 AI 트렌드 분석")
            st.markdown(trends['analysis'])
            
            st.download_button(
                "📥 트렌드 분석 다운로드",
                trends['analysis'],
                file_name="01_trends.txt"
            )
    
    # Tab 2: 메시지
    with tab2:
        if 'messages' in st.session_state.workflow_results:
            messages = st.session_state.workflow_results['messages']
            
            st.markdown("### 💬 마케팅 메시지 전략")
            
            if messages.get('messages'):
                for i, msg in enumerate(messages['messages'], 1):
                    with st.expander(f"메시지 {i}: {msg['trend_title'][:40]}...", expanded=(i == 1)):
                        st.markdown(f"**원본 트렌드**: {msg['trend_title']}")
                        st.markdown(f"**밈 점수**: {msg['trend_score']}점")
                        st.markdown("---")
                        st.markdown(msg['content'])
            else:
                st.markdown(messages['analysis'])
            
            st.download_button(
                "📥 메시지 전략 다운로드",
                messages['analysis'],
                file_name="02_messages.txt"
            )
    
    # Tab 3: 기획안
    with tab3:
        if 'concepts' in st.session_state.workflow_results:
            concepts = st.session_state.workflow_results['concepts']
            
            st.markdown("### 🎨 영상 기획안")
            
            concept_tabs = st.tabs(["📱 A안", "🎬 B안", "✨ C안"])
            
            for i, tab in enumerate(concept_tabs):
                with tab:
                    st.markdown(concepts['analysis'])
            
            st.download_button(
                "📥 기획안 다운로드",
                concepts['analysis'],
                file_name="03_concepts.txt"
            )
    
    # Tab 4: 고객 반응
    with tab4:
        if 'feedback' in st.session_state.workflow_results:
            feedback = st.session_state.workflow_results['feedback']
            
            st.markdown("### 👥 실제 고객 반응")
            st.caption("선택한 타겟 오디언스 기반 페르소나 인터뷰")
            
            for item in feedback['feedbacks']:
                persona = item['persona']
                
                with st.expander(
                    f"👤 {persona['name']} ({persona['age']}세, {persona['trait']})",
                    expanded=True
                ):
                    col1, col2 = st.columns([1, 4])
                    
                    with col1:
                        st.markdown(f"""
                        <div style="
                            width: 80px; height: 80px;
                            border-radius: 50%;
                            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                            display: flex;
                            align-items: center;
                            justify-content: center;
                            font-size: 35px;
                            margin: 0 auto;
                        ">{persona['emoji']}</div>
                        """, unsafe_allow_html=True)
                    
                    with col2:
                        st.markdown(f"**{persona['name']}**")
                        st.caption(f"{persona['age']}세 • {persona['trait']}")
                        st.caption(f"💬 \"{persona['tagline']}\"")
                    
                    st.markdown("---")
                    st.markdown(item['feedback'])
            
            # 전체 피드백 다운로드
            all_feedback = '\n\n'.join([
                f"=== {item['persona']['name']} ===\n{item['feedback']}"
                for item in feedback['feedbacks']
            ])
            
            st.download_button(
                "📥 고객 반응 다운로드",
                all_feedback,
                file_name="04_customer_feedback.txt"
            )
    
    # Tab 5: 제작 가이드
    with tab5:
        if 'production' in st.session_state.workflow_results:
            production = st.session_state.workflow_results['production']
            
            st.markdown("### 🎬 Higgsfield AI 제작 가이드")
            
            # 가이드 전체
            st.markdown(production['guide'])
            
            st.markdown("---")
            
            # Higgsfield 프롬프트 복사
            st.markdown("### 📋 Higgsfield 프롬프트 (복사용)")
            
            higgsfield_code = production.get('higgsfield_code', production['guide'])
            
            st.code(higgsfield_code, language="text")
            
            st.info("""
            💡 **사용 방법:**
            1. 위 코드 복사 (우측 상단 복사 버튼)
            2. Higgsfield.ai 접속
            3. 프롬프트 창에 붙여넣기
            4. Generate 클릭!
            """)
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.download_button(
                    "📥 제작 가이드 전체 다운로드",
                    production['guide'],
                    file_name="05_production_guide.txt",
                    use_container_width=True
                )
            
            with col2:
                st.download_button(
                    "📋 Higgsfield 프롬프트만 다운로드",
                    higgsfield_code,
                    file_name="higgsfield_prompts.txt",
                    type="primary",
                    use_container_width=True
                )

# 푸터
st.markdown("---")
st.markdown("""
<div style='text-align: center; color: gray;'>
    <p>🇰🇷 한국 트렌드 기반 AI 릴스 자동 제작 시스템</p>
    <p>Made with ❤️ using Streamlit + Claude AI + YouTube Data API (KR)</p>
</div>
""", unsafe_allow_html=True)
