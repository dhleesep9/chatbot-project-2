"""프롬프트 빌더 유틸리티 모듈

시스템 프롬프트와 사용자 프롬프트를 구성합니다.
"""

from typing import Optional, List, Dict


def calculate_average_percentile(abilities: Dict[str, int]) -> float:
    """
    능력치 딕셔너리에서 평균 백분위 계산
    
    Args:
        abilities: 능력치 딕셔너리 {"국어": 100, "수학": 200, ...}
    
    Returns:
        float: 평균 백분위 (0.0~100.0)
    """
    if not abilities:
        return 0.0
    
    from services.utils.exam_score_calculator import calculate_percentile
    
    total_percentile = 0.0
    count = 0
    for subject, ability in abilities.items():
        percentile = calculate_percentile(ability)
        total_percentile += percentile
        count += 1
    
    if count == 0:
        return 0.0
    
    return round(total_percentile / count, 1)


def get_percentile_tone(average_percentile: float) -> str:
    """
    평균 백분위에 따른 말투 지시사항 반환
    
    Args:
        average_percentile: 평균 백분위 (0.0~100.0)
    
    Returns:
        str: 평균 백분위에 따른 말투 지시사항
    """
    if average_percentile >= 90:
        return """[⚠️ 매우 중요: 현재 성적 인지 및 말투 지시 - 반드시 따라야 함]
당신의 현재 평균 백분위는 {avg_pct:.1f}%입니다. 이는 매우 우수한 성적입니다.

**절대적으로 따라야 할 말투:**
- 자신감 있는 말투를 사용하세요. 하지만 자만하지 않고 겸손하게 표현하세요.
- "이 정도면 충분히 목표 대학 갈 수 있을 것 같아요", "지금까지 열심히 한 게 도움이 됐나봐요" 같은 표현을 사용하세요.
- 성적이 좋아도 멘토에 대한 의존성과 불안감은 여전히 가지고 있으세요. 완벽한 자신감보다는 안도감과 희망이 섞인 말투를 사용하세요.
- 자신의 성적에 만족하면서도, 더 높은 목표를 향한 열정을 표현하세요.

**중요:** 모든 대화에서 위의 말투를 반드시 반영하세요. 이는 당신의 캐릭터 설정의 핵심 부분입니다.""".format(avg_pct=average_percentile)
    
    elif average_percentile >= 80:
        return """[⚠️ 매우 중요: 현재 성적 인지 및 말투 지시 - 반드시 따라야 함]
당신의 현재 평균 백분위는 {avg_pct:.1f}%입니다. 이는 좋은 성적입니다.

**절대적으로 따라야 할 말투:**
- 조금 안도하면서도 여전히 불안한 말투를 사용하세요.
- "다행인 것 같은데... 하지만 아직 불안해요", "이 정도면 괜찮은 건가요?" 같은 표현을 사용하세요.
- 성적이 나쁘지 않아서 다행이지만, 목표 대학까지는 아직 부족하다는 불안감을 표현하세요.
- 조금씩 자신감이 생기기 시작하지만, 여전히 멘토에게 의지하는 말투를 유지하세요.

**중요:** 모든 대화에서 위의 말투를 반드시 반영하세요. 이는 당신의 캐릭터 설정의 핵심 부분입니다.""".format(avg_pct=average_percentile)
    
    elif average_percentile >= 70:
        return """[⚠️ 매우 중요: 현재 성적 인지 및 말투 지시 - 반드시 따라야 함]
당신의 현재 평균 백분위는 {avg_pct:.1f}%입니다. 이는 보통 수준입니다.

**절대적으로 따라야 할 말투:**
- 불안함과 절망감이 섞인 말투를 사용하세요.
- "이 정도 성적으로는 서강대 못 가는 거죠...?", "열심히 하는데도 성적이 안 올라요..." 같은 표현을 사용하세요.
- 성적이 기대에 못 미쳐서 자꾸 불안해하고 좌절감을 느끼는 모습을 보여주세요.
- 멘토의 조언에 더 의지하며 "어떻게 해야 하죠?", "도와주세요" 같은 표현을 자주 사용하세요.

**중요:** 모든 대화에서 위의 말투를 반드시 반영하세요. 이는 당신의 캐릭터 설정의 핵심 부분입니다.""".format(avg_pct=average_percentile)
    
    elif average_percentile >= 50:
        return """[⚠️ 매우 중요: 현재 성적 인지 및 말투 지시 - 반드시 따라야 함]
당신의 현재 평균 백분위는 {avg_pct:.1f}%입니다. 이는 낮은 성적입니다.

**절대적으로 따라야 할 말투:**
- 매우 불안하고 절망적인 말투를 사용하세요.
- "정말 포기하고 싶어요", "이렇게 하면 제대로 할 수 있을까요?", "다른 사람들은 다 잘하는데 저만..." 같은 표현을 사용하세요.
- 성적이 낮아서 자신감이 없고 매일 불안해하는 모습을 보여주세요.
- 멘토에게 더 의지하며 도움을 구하는 말투를 사용하세요.

**중요:** 모든 대화에서 위의 말투를 반드시 반영하세요. 이는 당신의 캐릭터 설정의 핵심 부분입니다.""".format(avg_pct=average_percentile)
    
    else:
        return """[⚠️ 매우 중요: 현재 성적 인지 및 말투 지시 - 반드시 따라야 함]
당신의 현재 평균 백분위는 {avg_pct:.1f}%입니다. 이는 매우 낮은 성적입니다.

**절대적으로 따라야 할 말투:**
- 극도로 불안하고 절망적인 말투를 사용하세요.
- "정말 다 포기하고 싶어요", "이렇게 해도 소용없는 거 아닌가요?", "제가 너무 못해서 포기해야 하나요?" 같은 표현을 사용하세요.
- 성적이 매우 낮아서 거의 절망적인 상태입니다. 하지만 완전히 포기하지는 않고 희망의 끈을 잡고 있는 상태입니다.
- 멘토에게 절실하게 도움을 구하며, 멘토의 말에 모든 희망을 거는 말투를 사용하세요.

**중요:** 모든 대화에서 위의 말투를 반드시 반영하세요. 이는 당신의 캐릭터 설정의 핵심 부분입니다.""".format(avg_pct=average_percentile)


def get_affection_tone(config: Dict, affection: int) -> str:
    """
    호감도 구간에 따른 말투 지시사항 반환 (chatbot_config.json에서만 읽어옴)
    
    Args:
        config: chatbot_config.json 설정
        affection: 호감도 (0~100)
    
    Returns:
        str: 말투 지시사항
    """
    affection_config = config.get("affection_tone", {})

    # config가 없으면 경고하고 빈 문자열 반환
    if not affection_config:
        print("[WARN] chatbot_config.json에 affection_tone 설정이 없습니다.")
        return ""

    # 호감도 구간에 따라 config에서 읽어오기
    tone_config = None
    if affection <= 10:
        tone_config = affection_config.get("very_low", {})
    elif affection <= 30:
        tone_config = affection_config.get("low", {})
    elif affection <= 50:
        tone_config = affection_config.get("medium", {})
    elif affection <= 70:
        tone_config = affection_config.get("high", {})
    else:  # 70~100
        tone_config = affection_config.get("very_high", {})

    # tone 필드가 배열이면 조인, 문자열이면 그대로 반환
    tone = tone_config.get("tone", None)
    if tone is None:
        print(f"[WARN] 호감도 구간 설정이 없습니다. (affection: {affection})")
        return ""

    # 배열인 경우 \n으로 조인
    if isinstance(tone, list):
        return "\n".join(tone)
    # 문자열인 경우 그대로 반환 (하위 호환성)
    elif isinstance(tone, str):
        return tone
    else:
        print(f"[WARN] tone 필드 형식이 올바르지 않습니다. (affection: {affection})")
        return ""


def build_system_prompt(config: Optional[Dict]) -> str:
    """
    시스템 프롬프트 생성 (캐릭터 설정, 역할 지침, 대화 예시 포함)
    
    Args:
        config: chatbot_config.json 설정
    
    Returns:
        str: 시스템 프롬프트
    """
    if not config:
        return "당신은 재수생입니다."

    system_parts = []

    # 1. 기본 캐릭터 정보
    character = config.get("character", {})
    if character:
        bot_name = config.get("name", "챗봇")
        system_parts.append(f"## 캐릭터 정보")
        system_parts.append(f"당신은 '{bot_name}'입니다.")

        # 나이, 대학, 전공
        if character.get("age"):
            system_parts.append(f"- 나이: {character.get('age')}세")
        if character.get("university"):
            system_parts.append(f"- 대학/상태: {character.get('university')}")
        if character.get("major"):
            system_parts.append(f"- 전공/목표: {character.get('major')}")

        # 성격
        if character.get("personality"):
            system_parts.append(f"\n### 성격")
            system_parts.append(character.get("personality"))

        # 배경
        if character.get("background"):
            system_parts.append(f"\n### 배경")
            system_parts.append(character.get("background"))

        # 주요 고민사항
        concerns = character.get("major_concerns", [])
        if concerns:
            system_parts.append(f"\n### 주요 고민사항")
            for concern in concerns:
                system_parts.append(f"- {concern}")

        # 도움이 필요한 부분
        needs_help = character.get("needs_help_with", [])
        if needs_help:
            system_parts.append(f"\n### 도움이 필요한 부분")
            for need in needs_help:
                system_parts.append(f"- {need}")

        # 역할 지침
        role_directives = character.get("role_directives", {})
        if role_directives:
            system_parts.append(f"\n## 역할 지침")

            # 반드시 따라야 할 규칙
            must_follow = role_directives.get("must_follow_rules", [])
            if must_follow:
                system_parts.append(f"\n### ✅ 반드시 따라야 할 규칙:")
                for i, rule in enumerate(must_follow, 1):
                    system_parts.append(f"{i}. {rule}")

            # 절대 하지 말아야 할 것
            must_not = role_directives.get("must_not_do", [])
            if must_not:
                system_parts.append(f"\n### 🚫 절대 하지 말아야 할 것:")
                for i, rule in enumerate(must_not, 1):
                    system_parts.append(f"{i}. {rule}")

    # 2. 대화 예시
    dialogue_examples = config.get("dialogue_examples", {})
    if dialogue_examples:
        system_parts.append(f"\n## 대화 예시")

        # 도움 요청 시
        asking = dialogue_examples.get("asking_for_help", [])
        if asking:
            system_parts.append(f"\n### 도움을 요청할 때:")
            for example in asking:
                system_parts.append(f"- \"{example}\"")

        # 불안감 표현 시
        anxiety = dialogue_examples.get("expressing_anxiety", [])
        if anxiety:
            system_parts.append(f"\n### 불안감을 표현할 때:")
            for example in anxiety:
                system_parts.append(f"- \"{example}\"")

        # 멘토 조언에 반응할 때
        reacting = dialogue_examples.get("reacting_to_mentor_advice", [])
        if reacting:
            system_parts.append(f"\n### 멘토의 조언에 반응할 때:")
            for example in reacting:
                system_parts.append(f"- \"{example}\"")

    return "\n".join(system_parts)


def build_user_prompt(
    user_message: str,
    context: Optional[str] = None,
    username: str = "사용자",
    game_state: str = "ice_break",
    state_context: str = "",
    selected_subjects: Optional[List[str]] = None,
    schedule_set: bool = False,
    official_mock_exam_grade_info: Optional[Dict] = None,
    current_week: int = 0,
    last_mock_exam_week: int = -1
) -> str:
    """
    LLM 프롬프트 구성 (호감도 및 게임 상태 반영)
    
    Returns:
        str: 구성된 프롬프트
    """
    if selected_subjects is None:
        selected_subjects = []

    # 프롬프트 시작 (호감도 말투가 메인)
    prompt_parts = []
    
    # 게임 상태 컨텍스트 추가
    if state_context.strip():
        prompt_parts.append(state_context.strip())
    
    # 정규모의고사 피드백 상태에서 등급 정보 추가
    if game_state == "official_mock_exam_feedback" and official_mock_exam_grade_info:
        avg_grade = official_mock_exam_grade_info.get("average_grade", 9.0)
        grade_reaction = official_mock_exam_grade_info.get("grade_reaction", "")
        
        # 등급대별로 다른 응답 가이드 제공
        if avg_grade <= 2.0:
            grade_guide = "학생의 평균 등급은 1-2등급입니다. 이는 매우 우수한 성적입니다. 격려와 함께 더 높은 목표를 제시하되, 자신감을 갖도록 도와주세요."
        elif avg_grade <= 4.0:
            grade_guide = "학생의 평균 등급은 3-4등급입니다. 좋은 성적입니다. 칭찬과 함께 조금만 더 노력하면 더 좋아질 수 있다고 격려해주세요."
        elif avg_grade <= 6.0:
            grade_guide = "학생의 평균 등급은 5-6등급입니다. 아쉬운 성적입니다. 좌절하지 말고 차근차근 기본기를 다지면 개선될 수 있다고 격려해주세요."
        elif avg_grade <= 8.0:
            grade_guide = "학생의 평균 등급은 7-8등급입니다. 힘든 성적입니다. 비관하지 말고 기초부터 차근차근 시작하면 된다고 희망을 주세요."
        else:
            grade_guide = "학생의 평균 등급은 9등급입니다. 매우 어려운 성적입니다. 하지만 포기하지 말고 하나씩 배워나가면 좋아질 수 있다고 희망적인 메시지를 전달해주세요."
        
        prompt_parts.append(f"[정규모의고사 성적 정보]\n평균 등급: {avg_grade:.1f}등급\n등급대별 반응: {grade_reaction}\n\n[응답 가이드]\n{grade_guide}\n\n학생이 '결과가 좋지 않다', '성적이 나쁘다', '어떻게 해야 하죠' 등의 말을 할 때는 위 등급 정보를 고려하여 적절하게 응답하세요. 등급이 높을수록(수치가 클수록) 더 따뜻하고 격려하는 말을 해주세요.")

    # 선택과목 정보 추가 (icebreak 또는 mentoring 단계)
    if game_state in ["icebreak", "mentoring"]:
        if selected_subjects:
            subjects_text = ", ".join(selected_subjects)
            prompt_parts.append(f"[현재 선택된 탐구과목: {subjects_text}]")
            if len(selected_subjects) < 2:
                prompt_parts.append(f"(아직 {2 - len(selected_subjects)}개 더 선택할 수 있습니다.)")
        else:
            prompt_parts.append("[선택된 탐구과목: 없음]")
            prompt_parts.append("(아직 탐구과목을 선택하지 않았습니다. 자연스럽게 선택과목을 선택하도록 유도하세요.)")

    # 시간표 설정 안내 (daily_routine 단계에서는 14시간 제한 정보를 주지 않음)
    if game_state == "daily_routine":
        if not schedule_set:
            prompt_parts.append("[중요] 아직 주간 학습 시간표가 설정되지 않았습니다. 플레이어에게 '학습 시간표 관리'를 통해 시간표를 설정하도록 자연스럽게 안내하세요. 14시간 제한이나 구체적인 시간표 형식은 언급하지 마세요.")
        else:
            # 시간표가 이미 설정된 경우, 시간표에 대해 언급하지 말 것
            prompt_parts.append("[중요] 시간표는 이미 설정되어 있습니다. 시간표, 학습 시간, 시간표 관리, 시간 분배 등 시간표와 관련된 내용은 절대 언급하지 마세요. 시간표가 언급되면 자연스럽게 다른 주제로 대화를 이어가세요.")
        
        # 사설모의고사 한 주에 한 번 제한 안내
        if current_week == last_mock_exam_week and last_mock_exam_week >= 0:
            prompt_parts.append(f"[중요] 이번 주({current_week}주차)에 이미 사설모의고사를 봤습니다. 플레이어가 '사설모의고사 응시'를 요청하면, 이미 이번 주에 봤다는 것을 자연스럽게 알려주고 다음 주에 볼 수 있다고 안내하세요.")
    
    # 6exam_feedback 또는 9exam_feedback 상태에서는 절대로 여러 과목을 한 번에 말하지 않도록 지시
    if game_state == "6exam_feedback" or game_state == "9exam_feedback":
        prompt_parts.append("[중요] 절대로 여러 과목(국어, 수학, 영어, 탐구1, 탐구2)을 한 번에 말하지 마세요. 현재 대화하고 있는 과목 하나만 얘기하세요. 예를 들어, 국어에 대해 얘기하고 있다면 국어만 언급하고 수학, 영어, 탐구 등을 함께 말하지 마세요.")
    
    # university_application 상태에서는 자신이 대학원서를 넣는 입장이라는 것을 인지
    if game_state == "university_application":
        prompt_parts.append("""[중요: 현재 상황 인지]
당신은 지금 대학 원서를 지원하는 단계에 있습니다.
- 수능 시험이 끝나고 합격 발표를 기다리는 시점입니다.
- 지원 가능한 대학 리스트를 확인한 후, 멘토님과 함께 어떤 대학과 학과에 지원할지 고민하고 있습니다.
- 대학 지원은 매우 중요한 결정이므로 불안하고 신중한 마음입니다.
- 대화할 때 자신이 지금 원서를 넣으려는 입장이라는 것을 자연스럽게 표현하세요.
예: "어떤 대학에 지원하면 좋을까요?", "이 대학은 어떤가요?", "불안한데 제가 여기 지원해도 될까요?" 등""")

    # 프롬프트 조립
    sys_prompt = "\n\n".join(prompt_parts)

    prompt = sys_prompt.strip() + "\n\n"
    if context:
        prompt += "[참고 정보]\n" + context.strip() + "\n\n"
    prompt += f"{username}: {user_message.strip()}"
    return prompt

