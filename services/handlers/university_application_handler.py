"""University Application State Handler

대학 지원 state에서의 로직을 처리합니다.
- 지원 가능 대학 리스트 표시 (가군/나군/다군별)
- 대학 지원 처리 (0.5% 차이 내 지원 가능, 합격확률 50%)
- 가군/나군/다군 각각 합격 판정
- 모두 합격 시 사용자 선택 기능
- 엔딩 처리
"""

from typing import Dict, Any, Optional
from services.handlers.base_handler import BaseStateHandler
import re
import random


class UniversityApplicationHandler(BaseStateHandler):
    """university_application state handler"""

    def on_enter(self, username: str, context: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """
        university_application state 진입 시 지원 가능 대학 리스트 표시 (가군/나군/다군별)

        Args:
            username: 사용자 이름
            context: 실행 컨텍스트

        Returns:
            Dict: 처리 결과
        """
        # 성적 정보 가져오기
        score_storage = getattr(self.service, 'csat_exam_scores', {})
        exam_scores = score_storage.get(username, {}).get("scores")
        
        if not exam_scores:
            # 성적이 없는 경우 다시 계산
            exam_scores = self.service._calculate_mock_exam_scores(username)
            if not hasattr(self.service, 'csat_exam_scores'):
                self.service.csat_exam_scores = {}
            self.service.csat_exam_scores[username] = {"scores": exam_scores}
        
        # 평균 백분위 계산
        percentiles = [exam_scores[subject]['percentile'] for subject in ["국어", "수학", "영어", "탐구1", "탐구2"] if subject in exam_scores]
        avg_percentile = sum(percentiles) / len(percentiles) if percentiles else 0.0
        
        # 대학 정보 로드
        universities = self.service._get_university_admissions_info()
        
        # 가군/나군/다군별로 지원 가능 대학 필터링
        # 모든 대학 지원 가능하나 합격확률이 다름:
        # - 평균 백분위 >= 커트라인: 100% (안정)
        # - 커트라인 - 0.5% < 평균 백분위 < 커트라인: 50% (소신)
        # - 그 외: 1% (도전)
        groups = {
            "가군": [],
            "나군": [],
            "다군": []
        }
        
        for uni in universities:
            group = uni.get('group', '가군')  # 기본값: 가군
            cutoff = uni.get('cutoff_percentile', 0)
            
            # 정확히 지원 가능 (100% 합격확률)
            if avg_percentile >= cutoff:
                groups[group].append({
                    **uni,
                    'pass_probability': 100,
                    'status': '안정'
                })
            # 0.5% 차이 내 (50% 합격확률)
            elif cutoff - 0.5 <= avg_percentile < cutoff:
                groups[group].append({
                    **uni,
                    'pass_probability': 50,
                    'status': '소신'
                })
            # 그 외 모든 대학 (1% 합격확률)
            else:
                groups[group].append({
                    **uni,
                    'pass_probability': 1,
                    'status': '도전'
                })
        
        # 각 군별로 백분위 순 정렬
        for group in groups:
            groups[group].sort(key=lambda x: x.get('cutoff_percentile', 0), reverse=True)
        
        # 지원 가능 대학 리스트 메시지 생성
        narration = f"평균 백분위: {avg_percentile:.1f}%\n\n"
        narration += "📋 [지원 가능 대학/학과]\n\n"
        
        for group_name in ["가군", "나군", "다군"]:
            group_universities = groups[group_name]
            if group_universities:
                narration += f"━━━ {group_name} ━━━\n"
                for uni in group_universities:
                    if uni['pass_probability'] == 100:
                        status_icon = "✅"
                    elif uni['pass_probability'] == 50:
                        status_icon = "⚠️"
                    else:
                        status_icon = "🔴"
                    status_text = f"({uni['status']}, 합격확률 {uni['pass_probability']}%)"
                    narration += f"{status_icon} {uni['university']} {uni['department']} (커트라인: {uni['cutoff_percentile']}%) {status_text}\n"
                narration += "\n"
            else:
                narration += f"━━━ {group_name} ━━━\n없음\n\n"
        
        narration += "\n💡 안내:\n"
        narration += "- ✅ (안정): 평균 백분위가 커트라인 이상인 대학 (합격확률 100%)\n"
        narration += "- ⚠️ (소신): 평균 백분위가 커트라인 0.5% 이내인 대학 (합격확률 50%)\n"
        narration += "- 🔴 (도전): 그 외 모든 대학 (합격확률 1%)\n"
        narration += "- 각 군(가군/나군/다군)별로 한 곳씩 지원할 수 있습니다.\n"
        narration += "- 한 번에 여러 군을 지원하거나 한 군씩 지원할 수 있습니다.\n"
        narration += "- 형식: '가군 대학명 학과명, 나군 대학명 학과명, 다군 대학명 학과명' 또는 한 군씩 입력\n"
        narration += "예: '가군 서강대학교 경영학과, 나군 연세대학교 경제학과, 다군 한양대학교 경영학부'\n"
        narration += "또는: '가군 서강대학교 경영학과' (한 군씩 순차 지원 가능)"
        
        print(f"[UNIVERSITY_APPLICATION] {username}의 지원 가능 대학 리스트 표시 - 평균 백분위: {avg_percentile:.1f}%")
        
        # 지원 가능 대학 정보 저장
        if not hasattr(self.service, 'university_application_info'):
            self.service.university_application_info = {}
        self.service.university_application_info[username] = {
            'groups': groups,
            'avg_percentile': avg_percentile,
            'exam_scores': exam_scores,
            'applications': {}  # 가군/나군/다군별 지원 정보
        }
        
        return {
            'skip_llm': True,  # LLM 호출 건너뛰기
            'reply': None,
            'narration': narration,
            'transition_to': None
        }

    def handle(self, username: str, user_message: str, context: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """
        대학 지원 로직 처리 (가군/나군/다군별)

        Args:
            username: 사용자 이름
            user_message: 사용자 입력 메시지
            context: 실행 컨텍스트

        Returns:
            Dict: 처리 결과 (엔딩 포함)
        """
        # 저장된 지원 가능 대학 정보 가져오기
        application_info = getattr(self.service, 'university_application_info', {}).get(username, {})
        groups = application_info.get('groups', {})
        applications = application_info.get('applications', {})
        
        if not groups:
            # 정보가 없으면 다시 로드
            return self.on_enter(username, context)
        
        # 가군/나군/다군 추출
        group_pattern = r'(가군|나군|다군)'
        group_match = re.search(group_pattern, user_message)
        
        # 대학명과 학과명 추출
        university_pattern = r'([가-힣]+(?:대학교|대학))'
        department_pattern = r'([가-힣]+(?:과|학과|전공|계열|학부))'
        
        university_match = re.search(university_pattern, user_message)
        department_match = re.search(department_pattern, user_message)
        
        print(f"[UNIVERSITY_APPLICATION] 추출 시도 - group: {group_match.group(1) if group_match else None}, university: {university_match.group(1) if university_match else None}, department: {department_match.group(1) if department_match else None}")
        
        # 대학 지원 관련 키워드 확인
        support_keywords = ["지원", "합격", "입학", "대학", "학과", "가군", "나군", "다군"]
        has_support_keyword = any(keyword in user_message for keyword in support_keywords)
        
        # 대학명/학과명/군도 없고 대학 지원 관련 키워드도 없으면 일반 대화로 처리
        if not (group_match and university_match and department_match) and not has_support_keyword:
            print(f"[UNIVERSITY_APPLICATION] 일반 대화로 처리 (대학 지원 관련 키워드 없음)")
            return None  # None 반환 시 LLM이 일반 대화 처리
        
        # 선택 대기 상태인 경우 (모두 합격 후 선택)
        if hasattr(self.service, 'university_selection_state') and username in self.service.university_selection_state:
            return self._handle_university_selection(username, user_message, context)
        
        # 여러 군을 한번에 입력한 경우 처리 (쉼표나 줄바꿈으로 구분)
        multiple_applications = self._parse_multiple_applications(user_message, groups, applications)
        if multiple_applications:
            return self._handle_multiple_applications(username, multiple_applications, applications, application_info, context)
        
        # 가군/나군/다군과 대학명, 학과명이 모두 추출되었을 때 지원 처리 (단일 지원)
        if group_match and university_match and department_match:
            applied_group = group_match.group(1)
            applied_university = university_match.group(1).strip()
            applied_department = department_match.group(1).strip()
            
            print(f"[UNIVERSITY_APPLICATION] 추출된 군: '{applied_group}', 대학: '{applied_university}', 학과: '{applied_department}'")
            
            # 해당 군의 지원 가능 대학 목록에서 확인
            group_universities = groups.get(applied_group, [])
            matched_uni = None
            
            for uni in group_universities:
                if applied_university in uni['university'] or uni['university'] in applied_university:
                    if applied_department in uni['department'] or uni['department'] in applied_department:
                        matched_uni = uni
                        break
            
            # 목록에 없는 대학/학과인 경우
            if not matched_uni:
                print(f"[UNIVERSITY_APPLICATION] 유효하지 않은 대학/학과 입력: {applied_group} {applied_university} {applied_department}")
                return {
                    'skip_llm': True,
                    'reply': f"멘토님, '{applied_group} {applied_university} {applied_department}'는 지원 가능한 대학 목록에 없는 것 같아요. 다시 확인하고 입력해주시겠어요?",
                    'narration': f"⚠️ '{applied_group} {applied_university} {applied_department}'는 지원 가능한 대학 목록에 없는 학과입니다.\n\n지원하고 싶은 대학과 학과를 '군 대학명 학과명' 형식으로 다시 입력해주세요.",
                    'transition_to': None,
                    'game_ended': False
                }
            
            # 해당 군에 이미 지원했는지 확인
            if applied_group in applications:
                return {
                    'skip_llm': True,
                    'reply': f"멘토님, {applied_group}에는 이미 지원했어요. 다른 군에 지원하거나 현재 상태를 확인해주세요.",
                    'narration': f"⚠️ {applied_group}에는 이미 지원했습니다.\n\n현재 지원 현황:\n" + self._format_applications(applications),
                    'transition_to': None,
                    'game_ended': False
                }
            
            # 지원 정보 저장
            applications[applied_group] = {
                'university': matched_uni['university'],
                'department': matched_uni['department'],
                'pass_probability': matched_uni['pass_probability'],
                'cutoff_percentile': matched_uni['cutoff_percentile']
            }
            
            application_info['applications'] = applications
            print(f"[UNIVERSITY_APPLICATION] {username}의 {applied_group} 지원: {matched_uni['university']} {matched_uni['department']}")
            
            # 모든 군에 지원했는지 확인 (가군/나군/다군 모두)
            if len(applications) >= 3:
                # 모든 군에 지원 완료 - 합격 판정 후 선택 화면
                return self._handle_all_applications_complete(username, applications, application_info, context)
            else:
                # 아직 지원할 군이 남아있음
                remaining_groups = [g for g in ["가군", "나군", "다군"] if g not in applications]
                narration = f"✅ {applied_group}에 {matched_uni['university']} {matched_uni['department']} 지원 완료!\n\n"
                narration += f"현재 지원 현황:\n{self._format_applications(applications)}\n\n"
                narration += f"남은 지원 가능 군: {', '.join(remaining_groups)}\n"
                narration += f"'{', '.join(remaining_groups)[0]} 대학명 학과명' 형식으로 계속 지원하세요."
                
                return {
                    'skip_llm': True,
                    'reply': f"멘토님, {applied_group}에 {matched_uni['university']} {matched_uni['department']} 지원 완료했어요!",
                    'narration': narration,
                    'transition_to': None,
                    'game_ended': False
                }
        else:
            # 형식이 맞지 않는 경우 안내 메시지
            missing_info = []
            if not group_match:
                missing_info.append("군(가군/나군/다군)")
            if not university_match:
                missing_info.append("대학명")
            if not department_match:
                missing_info.append("학과명")
            
            guidance_msg = f"지원하고 싶은 {', '.join(missing_info)}을 '군 대학명 학과명' 형식으로 명확하게 입력해주세요.\n"
            guidance_msg += f"예: '가군 서강대학교 경영학과', '나군 연세대학교 경제학과', '다군 한양대학교 경영학부'"
            
            return {
                'skip_llm': False,
                'reply': None,
                'narration': guidance_msg,
                'transition_to': None
            }
    
    def _parse_multiple_applications(self, user_message: str, groups: Dict, existing_applications: Dict) -> Optional[list]:
        """
        여러 군의 지원을 한번에 파싱
        
        예: "가군 서강대 경영학과, 나군 연세대 경제학과, 다군 한양대 경영학부"
        
        Returns:
            list of dict: [{'group': '가군', 'university': '...', 'department': '...'}, ...] 또는 None
        """
        # 쉼표, 줄바꿈, 또는 "그리고" 같은 구분자로 나누기
        # 쉼표나 줄바꿈으로 분리
        parts = re.split(r'[,\n]|그리고|and', user_message)
        
        parsed_applications = []
        
        for part in parts:
            part = part.strip()
            if not part:
                continue
            
            # 군, 대학명, 학과명 추출
            group_pattern = r'(가군|나군|다군)'
            university_pattern = r'([가-힣]+(?:대학교|대학))'
            department_pattern = r'([가-힣]+(?:과|학과|전공|계열|학부))'
            
            group_match = re.search(group_pattern, part)
            university_match = re.search(university_pattern, part)
            department_match = re.search(department_pattern, part)
            
            if group_match and university_match and department_match:
                parsed_group = group_match.group(1)
                parsed_university = university_match.group(1).strip()
                parsed_department = department_match.group(1).strip()
                
                # 해당 군의 지원 가능 대학 목록에서 확인
                group_universities = groups.get(parsed_group, [])
                matched_uni = None
                
                for uni in group_universities:
                    if parsed_university in uni['university'] or uni['university'] in parsed_university:
                        if parsed_department in uni['department'] or uni['department'] in parsed_department:
                            matched_uni = uni
                            break
                
                if matched_uni:
                    parsed_applications.append({
                        'group': parsed_group,
                        'university': matched_uni['university'],
                        'department': matched_uni['department'],
                        'pass_probability': matched_uni['pass_probability'],
                        'cutoff_percentile': matched_uni['cutoff_percentile']
                    })
        
        # 최소 2개 이상의 지원이 파싱되었을 때만 반환 (한개면 기존 단일 지원 로직 사용)
        return parsed_applications if len(parsed_applications) >= 2 else None
    
    def _handle_multiple_applications(self, username: str, parsed_applications: list, existing_applications: Dict, application_info: Dict, context: Dict[str, Any]) -> Dict[str, Any]:
        """여러 군의 지원을 한번에 처리"""
        new_applications = {}
        errors = []
        successes = []
        
        for app in parsed_applications:
            group = app['group']
            
            # 이미 지원한 군인지 확인
            if group in existing_applications:
                errors.append(f"{group}: 이미 지원했습니다.")
                continue
            
            # 중복 군 확인 (같은 메시지에서 같은 군을 여러 번 지원한 경우)
            if group in new_applications:
                errors.append(f"{group}: 중복 지원입니다.")
                continue
            
            # 지원 정보 저장
            new_applications[group] = {
                'university': app['university'],
                'department': app['department'],
                'pass_probability': app['pass_probability'],
                'cutoff_percentile': app['cutoff_percentile']
            }
            successes.append(f"{group}: {app['university']} {app['department']}")
        
        # 기존 지원 정보에 새 지원 정보 추가
        existing_applications.update(new_applications)
        application_info['applications'] = existing_applications
        
        # 결과 메시지 생성
        narration = ""
        if successes:
            narration += "✅ 지원 완료:\n"
            for success in successes:
                narration += f"- {success}\n"
            narration += "\n"
        
        if errors:
            narration += "⚠️ 오류:\n"
            for error in errors:
                narration += f"- {error}\n"
            narration += "\n"
        
        narration += f"현재 지원 현황:\n{self._format_applications(existing_applications)}\n"
        
        # 모든 군에 지원했는지 확인
        if len(existing_applications) >= 3:
            narration += "\n모든 군에 지원을 완료했습니다! 합격 판정을 진행합니다..."
            return self._handle_all_applications_complete(username, existing_applications, application_info, context)
        else:
            remaining_groups = [g for g in ["가군", "나군", "다군"] if g not in existing_applications]
            narration += f"\n남은 지원 가능 군: {', '.join(remaining_groups)}\n"
            narration += f"남은 군에 계속 지원하거나, 모두 완료되면 합격 판정이 진행됩니다."
            
            reply_parts = []
            if successes:
                reply_parts.append(f"멘토님, {', '.join(successes)} 지원 완료했어요!")
            if errors:
                reply_parts.append(f"다만 {', '.join(errors)} 발생했습니다.")
            
            return {
                'skip_llm': True,
                'reply': " ".join(reply_parts) if reply_parts else "지원을 처리했습니다.",
                'narration': narration,
                'transition_to': None,
                'game_ended': False
            }
    
    def _format_applications(self, applications: Dict[str, Dict]) -> str:
        """지원 현황 포맷팅"""
        if not applications:
            return "아직 지원하지 않았습니다."
        
        text = ""
        for group in ["가군", "나군", "다군"]:
            if group in applications:
                app = applications[group]
                text += f"- {group}: {app['university']} {app['department']} (합격확률: {app['pass_probability']}%)\n"
            else:
                text += f"- {group}: 미지원\n"
        return text.strip()
    
    def _handle_all_applications_complete(self, username: str, applications: Dict[str, Dict], application_info: Dict, context: Dict[str, Any]) -> Dict[str, Any]:
        """모든 군에 지원 완료 시 합격 판정 및 선택 처리"""
        # 각 군별 합격 판정
        pass_results = {}
        
        for group in ["가군", "나군", "다군"]:
            if group not in applications:
                continue
                
            app = applications[group]
            pass_prob = app['pass_probability']
            
            # 합격 여부 판정 (확률에 따라)
            is_passed = random.random() * 100 < pass_prob
            pass_results[group] = {
                **app,
                'passed': is_passed
            }
        
        # 합격한 군 찾기
        passed_groups = [group for group, result in pass_results.items() if result['passed']]
        
        print(f"[UNIVERSITY_APPLICATION] {username}의 합격 판정 결과: {pass_results}")
        print(f"[UNIVERSITY_APPLICATION] 합격한 군: {passed_groups}")
        
        # 합격한 군이 없으면 불합격 엔딩
        if not passed_groups:
            return self._handle_rejection_ending(username, pass_results, application_info)
        
        # 합격한 군이 하나면 바로 합격
        if len(passed_groups) == 1:
            passed_group = passed_groups[0]
            passed_result = pass_results[passed_group]
            return self._handle_single_pass_ending(username, passed_group, passed_result, application_info)
        
        # 합격한 군이 여러 개면 사용자에게 선택 권한 부여
        # 선택 대기 상태로 저장
        if not hasattr(self.service, 'university_selection_state'):
            self.service.university_selection_state = {}
        
        self.service.university_selection_state[username] = {
            'passed_groups': passed_groups,
            'pass_results': pass_results,
            'application_info': application_info
        }
        
        # 선택 화면 표시
        narration = "🎉 합격 발표 결과\n\n"
        narration += "축하합니다! 여러 군에서 합격했습니다!\n\n"
        narration += "━━━ 합격 내역 ━━━\n"
        
        for group in passed_groups:
            result = pass_results[group]
            narration += f"✅ {group}: {result['university']} {result['department']}\n"
        
        narration += "\n가고 싶은 대학을 선택해주세요.\n"
        narration += "'가군', '나군', 또는 '다군' 중 하나를 입력하세요.\n"
        narration += f"예: '가군', '나군 선택', '다군으로 가고 싶어요'"
        
        return {
            'skip_llm': True,
            'reply': "멘토님... 여러 곳에서 합격했어요! 어떤 대학으로 가야 할까요?",
            'narration': narration,
            'transition_to': None,
            'game_ended': False,
            'awaiting_selection': True  # 선택 대기 플래그
        }
    
    def _handle_single_pass_ending(self, username: str, passed_group: str, passed_result: Dict, application_info: Dict) -> Dict[str, Any]:
        """단일 합격 엔딩 처리"""
        final_university = passed_result['university']
        final_department = passed_result['department']
        
        # 성적 정보
        exam_scores = application_info.get('exam_scores', {})
        score_text = " ".join([f"{subject} {data['grade']}등급" for subject, data in exam_scores.items()])
        
        # 서가윤의 호감도 가져오기
        affection = self.service._get_affection(username)
        
        # LLM을 통해 서가윤의 캐릭터에 맞는 합격 엔딩 메시지 생성
        ending_prompt = f"""멘토님, 합격 발표를 확인했어요... 잠깐, 이게... 이게 정말...?

합격 확인 결과:
- 군: {passed_group}
- 대학: {final_university}
- 학과: {final_department}
- 이름: 서가윤

서가윤이 지금 합격 발표 페이지를 보고 있고, 자신의 이름과 함께 "{passed_group} {final_university} {final_department}" 합격 내역을 확인하고 있습니다.

서가윤의 성격:
- 불안하고 감정 기복이 심하지만, 진심 어린 지지와 격려를 받으면 다시 용기를 얻는 성격
- 멘토에 대한 신뢰는 아직 완전하지 않아 방어적이지만, 동시에 진심으로 의지하고 싶어함
- 원래 목표는 서강대학교였지만, 지금 {passed_group} {final_university} {final_department}에 합격한 사실을 확인하고 있습니다

현재 호감도: {affection}/100

서가윤의 반응을 자연스럽게 표현해주세요:
1. 합격 발표를 확인하는 순간의 반응 (놀람, 믿기지 않음)
2. 자신의 이름과 "{passed_group} {final_university} {final_department}" 합격 내역을 직접 확인하며 반복하는 모습
3. "나... 정말 {passed_group} {final_university} {final_department}에 합격한 거예요?" 같은 식으로 자신의 합격을 확인하고 인지하는 과정
4. 합격 사실을 깨달은 후 기쁨과 안도감 표현
5. 멘토에게 감사하는 마음
6. 호감도에 따라 감정 표현의 차이 (낮으면 조금 어색하거나, 높으면 더 진심 어린 감사)

서가윤의 말투로, 3-4문장으로 자연스럽게 응답해주세요. 반드시 "{passed_group} {final_university} {final_department}"를 직접 언급하며 자신이 합격했다는 것을 확인하고 인지하는 모습을 보여주세요."""
        
        try:
            if not self.service.client:
                raise ValueError("OpenAI Client가 초기화되지 않았습니다.")
            
            response = self.service.client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": self.service._build_system_prompt()},
                    {"role": "user", "content": ending_prompt}
                ],
                temperature=0.9,
                max_tokens=200
            )
            
            seogayoon_reply = response.choices[0].message.content.strip()
            print(f"[UNIVERSITY_APPLICATION] LLM이 생성한 서가윤의 엔딩 메시지: {seogayoon_reply}")
            
        except Exception as e:
            print(f"[UNIVERSITY_APPLICATION] LLM 호출 실패, 기본 메시지 사용: {e}")
            seogayoon_reply = f"멘토님... 잠깐만요... 이게... 제 이름이... 서가윤... {passed_group} {final_university} {final_department}... 나... 정말 {passed_group} {final_university} {final_department}에 합격한 거예요? 정말 믿기지가 않아요...! 멘토 덕분에 여기까지 올 수 있었어요. 정말 고마워요...!"
        
        # 엔딩 나레이션 생성
        narration = f"📋 합격 발표 확인\n\n"
        narration += f"서가윤이 합격 발표 페이지를 확인하고 있습니다...\n\n"
        narration += f"🎓 합격 내역\n"
        narration += f"군: {passed_group}\n"
        narration += f"대학: {final_university}\n"
        narration += f"학과: {final_department}\n"
        narration += f"이름: 서가윤\n\n"
        narration += f"수능 성적: {score_text}\n\n"
        narration += f"🎉 축하합니다! 서가윤이 {passed_group} {final_university} {final_department}에 합격했습니다!\n\n"
        narration += f"수고하셨습니다. 게임을 완료하셨습니다."
        
        if not seogayoon_reply:
            seogayoon_reply = f"멘토님... 잠깐만요... 이게... 제 이름이... 서가윤... {passed_group} {final_university} {final_department}... 나... 정말 {passed_group} {final_university} {final_department}에 합격한 거예요? 정말 믿기지가 않아요...! 멘토 덕분에 여기까지 올 수 있었어요. 정말 고마워요...!"
        
        return {
            'skip_llm': True,
            'reply': seogayoon_reply,
            'narration': narration,
            'transition_to': None,
            'game_ended': True
        }
    
    def _handle_university_selection(self, username: str, user_message: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """합격한 여러 군 중에서 선택 처리"""
        selection_state = self.service.university_selection_state.get(username)
        if not selection_state:
            return None
        
        passed_groups = selection_state['passed_groups']
        pass_results = selection_state['pass_results']
        application_info = selection_state['application_info']
        
        # 사용자가 선택한 군 추출
        group_pattern = r'(가군|나군|다군)'
        group_match = re.search(group_pattern, user_message)
        
        if not group_match:
            return {
                'skip_llm': True,
                'reply': "멘토님, '가군', '나군', '다군' 중 하나를 선택해주세요.",
                'narration': f"⚠️ 합격한 군을 선택해주세요.\n\n합격 내역:\n" + "\n".join([f"- {g}: {pass_results[g]['university']} {pass_results[g]['department']}" for g in passed_groups]),
                'transition_to': None,
                'game_ended': False
            }
        
        selected_group = group_match.group(1)
        
        # 선택한 군이 합격한 군 목록에 있는지 확인
        if selected_group not in passed_groups:
            return {
                'skip_llm': True,
                'reply': f"멘토님, {selected_group}은 합격하지 못했어요. 합격한 군 중에서 선택해주세요.",
                'narration': f"⚠️ {selected_group}은 합격하지 못했습니다.\n\n합격 내역:\n" + "\n".join([f"- {g}: {pass_results[g]['university']} {pass_results[g]['department']}" for g in passed_groups]),
                'transition_to': None,
                'game_ended': False
            }
        
        # 선택 완료 - 엔딩 처리
        selected_result = pass_results[selected_group]
        
        # 선택 상태 삭제
        del self.service.university_selection_state[username]
        
        return self._handle_single_pass_ending(username, selected_group, selected_result, application_info)
    
    def _handle_rejection_ending(self, username: str, pass_results: Dict, application_info: Dict) -> Dict[str, Any]:
        """불합격 엔딩 처리"""
        narration = "📋 합격 발표 확인\n\n"
        narration += "서가윤이 합격 발표 페이지를 확인하고 있습니다...\n\n"
        narration += "━━━ 지원 내역 ━━━\n"
        
        for group in ["가군", "나군", "다군"]:
            if group in pass_results:
                result = pass_results[group]
                status = "✅ 합격" if result['passed'] else "❌ 불합격"
                narration += f"{group}: {result['university']} {result['department']} - {status}\n"
        
        narration += "\n안타깝게도 모든 군에서 불합격했습니다.\n"
        narration += "하지만 포기하지 마세요. 다시 도전할 수 있습니다.\n\n"
        narration += "수고하셨습니다."
        
        return {
            'skip_llm': False,  # LLM이 서가윤의 반응 생성
            'reply': None,
            'narration': narration,
            'transition_to': None,
            'game_ended': True
        }
