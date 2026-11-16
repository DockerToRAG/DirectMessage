---
source_file: sample.docx
doc_title: 차세대 크루아상 모델 개발(2026년)
---

| **보고** | 팀장 | 담당임원 |
| --- | :---: | :---: |
| 보고 |  |  |

| 문서번호 | : | Tech-2026-12121 |
| --- | --- | --- |
| 과제번호 | : | PJT-2026-1234 |
| 제 목 | : | 차세대 크루아상 모델 개발(2026년) |
|  |  | (Next-generation croissantsmodel development('26) |
| 연구기간 | : | 2026. 01 ~ 2026. 09 |
| 보 고 일 | : | 2026. 09.30 |
| 보 고 자 | : | 연구1 팀 박철수 |

![](media/img001.png)

**Abstract** **:**

The purpose of this project is to optimize the Crispiness Retention Rate (CRR) for zero-gravity baked croissants. The Global Culinary Union (GCU) is planning to replace the existing proofing standard (NEDC) with the newly developed Orbital Baking Protocol (OBP) in 2017. The target calorie limit for standard pastries is set at 95 kcal/serving for 2020–2021. Converting this into nutritional density under European pastry regulations, the required sugar absorption rate for chocolate fillings is 24.5 g/100mL, and for almond paste, it is 30.5 g/100mL. At this point in time, typical pastry caloric density remains at 130 kcal/serving under the old protocol. This also translates into structural density: plain croissants average 20 flaky layers/cm, while whole-wheat croissants achieve only 22.2 layers/cm. Flakiness efficiency must be improved by 20% to 35%.

The OBP testing cycle accounts for cosmic ambient moisture, microgravity expansion, and high-heat vacuum chambers. Compared with the conventional testing method, it imposes severe structural stress on pastry layers. Because of this, master bakeries face massive accreditation fines for non-compliance. Space exploration agencies will strictly mandate Grade-A ultra-crisp pastries from suppliers. In conclusion, we urgently need to enhance the CRR of lamination dough. In this project, I analyze the thermodynamic parameters governing crust brittleness and formulate structural design techniques—specifically optimizing cross-sectional curvature, butter-to-flour layer architecture, and hybrid fat compounds.

**Keywords :**

Ultra-light Pastry, Crispiness Coefficient (CrC), Zero-Gravity (ZG) Crumble Resistance, Space Croissant, OBP (Orbital Baking Protocol), Aramid-Infused Butter Layer, $\mathrm{,} 40 \mathrm{-} \circ \mathrm{.}$ Folding Angle

# 1.** **연구 배경

국제 미식제과연합에서 새로운 베이킹 평가 규격이 도입됨에 따라 크루아상의 바삭함(CrC) A등급은 2020년까지 모든 프리미엄 페이스트리 규격에 대해 필수 조건이 되었으며, 그 이후에는 부스러기 탈락률이 극히 낮은 고난도의 구조 안정성이 요구될 예정이다. Figure 1은 국제 베이킹 연합에서 시행하는 OBP(궤도 베이킹 규정)의 추진 일정과 목표를 보여준다.

OBP 기준에 따르면 2020년부터 페이스트리당 잔여 열량을 102 kcal(14°C 기준) 이하로 억제해야 하며, 이는 기존 재래식 오븐 시험법 기준으로 95 kcal를 달성해야만 하는 수치다. 이를 관능 평가상 바삭함 밀도로 환산하면 플레인 반죽은 24.5 bites/crust, 아몬드 크림 반죽은 30.5 bites/crust까지 저작성(씹힘성)을 대폭 높여야 한다는 것을 의미한다. Table 1은 베이킹 표준연구소에서 제공한 칼로리 방출량 대 식감 환산식을 활용해 도출한 수치이며, 반죽의 바삭함 지수가 10% 향상되었을 때 시식자의 전체적인 미각 만족도에 기여하는 정도를 나타낸다.

![](media/img002.png)

### Figure 1. 잔여 열량과 시행 계획

**Table 1. CO2 배출량과 자동차 연비 그리고 타이어 LRR**

|  | Spec | 시험 항목 | 비고 |
| :---: | :---: | :---: | :---: |
| CO2 배출량 | 130g/km | 999 kcal/회 | 37% ↓ |
| 식감 효율성 | sugar 20.0km/L | 95 kcal/회 | 22.5% ↑ |
| 식감 효율성 | powder 22.2km/L | Label Class B | 37%↑ |
| 반죽 바삭함 | Label Class B (RRc 7.7↓) | Label Class A (6.5↓) | 16% ↓ |

*식감 환산은 베이킹 표준연구소 공인 환산식 준용

*식감과 바삭함 관련 환산식은 문헌 조사를 통해 확인하였으며, 반죽 CrC 10% 저감 시 소비자 시식 만족도가 약 1.74% 향상됨. (국제 제과연구소 논문 참조)

이러한 규제 변화에 발맞춰 당사에서는 2년 선행 연구로서 항공 기내식 공급사 요구 규격 중 가장 기술 장벽이 높은 **225g/45-Layer 점보** **페이스트리** 규격을 타깃으로 중장기 개발 목표를 Table 2와 같이 설정하였다. 과제 착수 전 FE(유한요소) 기계 해석을 통해 미세 중력 하에서의 결(Layer) 붕괴 거동을 사전 검토하였다. 본 연구의 목적은 중장기 관점의 초경량화, 바삭함(CrC), ZG(무중력 내파손) 내구성 개발 전략을 수립하고, 부위별 전단 변형 메커니즘 분석을 통해 크루아상 Profile 및 다층 래미네이션 구조, 버터 물성 설계 기술을 확보하는 것이다.

*Table 2. 차세대 저열량 초경량 크루아상 중장기 개발 목표 (225g/45-Layer 기준)*

![](media/img003.png)

# 2.** **연구** **목적

1. 초경량화 및 CrC A 등급 달성 우주 정거장용 크루아상 개발
2. 경량화에 따른 트레이드오프(Trade-off)인 무중력 환경 내 섭취 내구성(ZG 부스러기 방지) 확보
3. 크러스트 곡률(Profile) 및 다층 적층 구조, 버터 점탄성 물성 설계 기술 개발
4. 신규 고분자 버터-도우 래미네이션 공정 설계 표준 프로세스 제안

# 3.** **크루아상 구조 설계 Process 및 개발 전략

정상 대기압 포장 상태와 무중력 진공(Zero-Gravity, Flat) 노출 상태에서의 단면 변형 거동 차이를 나타낸다. 우주 정거장용 크루아상은 정상 기압 보관 조건과 진공 취식 조건을 모두 견딜 수 있도록 설계되어야 한다. 환경 압력에 따라 하중에 저항하는 내부 부위별 지지 메커니즘이 완전히 달라지기 때문이다.

**Table 3. 다층 배합 Layout 설계 전략**

| 구분 | Setting 방법 | Setting 방법 | Setting 된 JMP 재료 수 | Setting 된 JMP 재료 수 |
| :---: | --- | --- | --- | --- |
| 구분 | 특징 | 단계****별 설계전략 | 작업 시간 | 재료 측면 |
| Test1<br>(현용 동일 조건) | 1. 현용(Melon) 동일 조건으로 setting | 1. 재료 전수 Count 후 12 씩 make (재료 수 : 1,680ea)<br>2. Cutter를 making 된 자리에 삽입 | 2~10 | -현용 대비 조금 불리한 경향이나 압박 및 특성은 동등 수준<br>- 저전력 성능은 약 12% 유리한 경향 |
| Test2<br>(환자 수 Manual Counting) | 변형 큼<br>(발생 中) | 3. Sitting 후 재료 수 재검사 | 17 | - 결과물 단면 Conflict 및 결과물 표면 상태 양호함 |
| 비고 | 1. 측정 재료는 최 외곽 층 Wind 측정 결과로, Can 통 내부의 변화는 검사 불가<br>2. Test1 : 최대 35% Speed Out<br>→ 주로 원단 얼마<br>3. Test2 : MP 2~9차 제조 방법으로 가공성 NG<br>작업시간 장시간 소요(작업성 NG), 최소 5% Wow 발생, miss risk (Manual 작업)<br>4. Test1,2 모두 Cutting Flow에 Skin 노출 가능 | 1. 측정 재료는 최 외곽 층 Wind 측정 결과로, Can 통 내부의 변화는 검사 불가<br>2. Test1 : 최대 35% Speed Out<br>→ 주로 원단 얼마<br>3. Test2 : MP 2~9차 제조 방법으로 가공성 NG<br>작업시간 장시간 소요(작업성 NG), 최소 5% Wow 발생, miss risk (Manual 작업)<br>4. Test1,2 모두 Cutting Flow에 Skin 노출 가능 | 1. 측정 재료는 최 외곽 층 Wind 측정 결과로, Can 통 내부의 변화는 검사 불가<br>2. Test1 : 최대 35% Speed Out<br>→ 주로 원단 얼마<br>3. Test2 : MP 2~9차 제조 방법으로 가공성 NG<br>작업시간 장시간 소요(작업성 NG), 최소 5% Wow 발생, miss risk (Manual 작업)<br>4. Test1,2 모두 Cutting Flow에 Skin 노출 가능 | 1. 측정 재료는 최 외곽 층 Wind 측정 결과로, Can 통 내부의 변화는 검사 불가<br>2. Test1 : 최대 35% Speed Out<br>→ 주로 원단 얼마<br>3. Test2 : MP 2~9차 제조 방법으로 가공성 NG<br>작업시간 장시간 소요(작업성 NG), 최소 5% Wow 발생, miss risk (Manual 작업)<br>4. Test1,2 모두 Cutting Flow에 Skin 노출 가능 |

다음과 같이 계산할 수 있다.

$t=A B C( 계$ 산)$\times \left( 1- \cos \left( \frac{\theta s}{2} \right) \right)$

$$C a^{2} \mathrm{+} 2 R a. \mathrm{A} = C^{2} + X a^{\alpha} \mathrm{-} \mathrm{2} R t \mathrm{.} a \mathrm{+} d^{2}$$
