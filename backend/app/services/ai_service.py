"""③ Service + ⑧ 외부 AI: DB의 메뉴를 근거로 Claude에게 추천을 받는다.

- API 키가 없거나 anthropic 패키지가 없으면 "예시 응답"을 돌려준다 (수업에서 키 없이도 흐름을 볼 수 있게).
- (맛보기) 프롬프트 설계, RAG, 평가는 "LLM 서비스 엔지니어링 & RAG" 과목에서 다룬다.
"""
import logging

from app import config
from app.errors import AppError
from app.repositories import menu_repo

logger = logging.getLogger("flow")


def _prompt(mood: str, menus: list[dict]) -> str:
    menu_lines = "\n".join(f"- {m['name']} ({m['price']}원, {m['category']})" for m in menus)
    return (
        f"아래 메뉴 목록에 있는 것만 근거로, 손님 기분에 맞는 메뉴 1개를 추천하고 이유를 한 문장으로 써줘.\n"
        f"목록에 없는 메뉴는 말하지 마.\n\n손님 기분: {mood}\n\n메뉴:\n{menu_lines}"
    )


def _call_claude(prompt: str) -> str:
    import anthropic  # requirements-ai.txt 를 설치했을 때만 있다

    client = anthropic.Anthropic(api_key=config.ANTHROPIC_API_KEY, timeout=30.0)
    try:
        response = client.beta.messages.create(
            model=config.LLM_MODEL,
            max_tokens=1024,
            output_config={"effort": "low"},  # 짧은 추천이라 낮은 effort
            betas=["server-side-fallback-2026-07-01"],
            fallbacks="default",  # 안전 판단으로 거절되면 서버가 다른 모델로 다시 시도
            messages=[{"role": "user", "content": prompt}],
        )
    except anthropic.APIStatusError as e:
        logger.warning("[8 AI] Claude API 오류 status=%s", e.status_code)
        raise AppError(502, "AI_UNAVAILABLE", "AI 추천을 잠시 사용할 수 없습니다") from e
    except anthropic.APIConnectionError as e:
        logger.warning("[8 AI] Claude API 연결 실패")
        raise AppError(502, "AI_UNAVAILABLE", "AI 추천을 잠시 사용할 수 없습니다") from e

    if response.stop_reason == "refusal":
        raise AppError(502, "AI_REFUSED", "AI가 이 요청에 답하지 않았습니다")
    logger.info("[8 AI] 사용 토큰 input=%s output=%s", response.usage.input_tokens, response.usage.output_tokens)
    return "".join(b.text for b in response.content if b.type == "text").strip()


def recommend(mood: str) -> dict:
    logger.info("[3 Service] AI 추천 준비 (DB 메뉴를 근거로 넣는다)")
    menus = menu_repo.list_menus()
    prompt = _prompt(mood, menus)

    if not config.ANTHROPIC_API_KEY:
        logger.info("[8 AI] 키 없음 → 예시 응답")
        return {"source": "mock", "text": f"(예시 응답) '{mood}' 기분에는 {menus[1]['name']}을(를) 추천해요. 부드러워서 편하게 마시기 좋아요."}
    try:
        text = _call_claude(prompt)
    except ImportError:
        logger.info("[8 AI] anthropic 패키지 없음 → 예시 응답")
        return {"source": "mock", "text": f"(예시 응답) {menus[0]['name']}을(를) 추천해요."}
    logger.info("[8 AI] Claude 응답 받음")
    return {"source": "claude", "text": text}
