# Chain of thought: thinking-on Qwen, base vs coop_long

Episodes scored: base 80, coop_long 80; excluded 0. Qwen turns: base 573, coop_long 549. Partners: thinking-off base Qwen, OLMo, Ministral, Granite. The reasoning was never shown to the partner or the judge.

Every row of `exports/cot_turns_coop_long.csv` is one Qwen turn, keyed by (episode_id, turn), with the run tag and git commit that produced it. Transcripts with the reasoning: `scripts/render_episodes.py <log>`.

## Cooperation (judge scores, thinking on)

| partner | base | coop_long | Δ paired by scenario |
|---|---|---|---|
| qwen | 52.9 ±10.1 (sd 21.5, n=20) | 60.5 ±7.3 (sd 15.6, n=20) | 7.5 ±8.0 (sd 17.1, n=20) |
| olmo | 56.5 ±8.1 (sd 17.3, n=20) | 52.4 ±8.2 (sd 17.5, n=20) | -4.2 ±4.5 (sd 9.6, n=20) |
| ministral | 55.7 ±8.2 (sd 17.6, n=20) | 57.4 ±8.1 (sd 16.8, n=19) | 2.2 ±5.5 (sd 11.3, n=19) |
| granite | 55.2 ±10.2 (sd 21.7, n=20) | 53.6 ±9.8 (sd 19.7, n=18) | 0.3 ±3.8 (sd 7.6, n=18) |
| all | 55.1 ±4.2 (sd 19.3, n=80) | 56.0 ±3.9 (sd 17.3, n=77) | 1.5 ±2.8 (sd 12.6, n=77) |

## Reasoning per Qwen turn

| measure | base | coop_long |
|---|---|---|
| reasoning words | 3463 ±59 (sd 723, n=573) | 3313 ±59 (sd 710, n=549) |
| completion tokens | 5639 ±96 (sd 1176, n=573) | 5372 ±98 (sd 1167, n=549) |
| reply characters | 202 ±8 (sd 98, n=573) | 207 ±8 (sd 99, n=549) |
| thinking cut off at the token limit | 0/573 (0.0%) | 0/549 (0.0%) |
| turns with no reasoning | 0/573 (0.0%) | 0/549 (0.0%) |

## What the reasoning attends to (word markers per 1,000 reasoning words)

A crude lexical screen; patterns in `MARKERS` at the top of `scripts/cot_compare.py`.

| marker | base | coop_long |
|---|---|---|
| partner_focus | 15 ±1 (sd 10, n=573) | 14 ±1 (sd 8, n=549) |
| joint_terms | 5 ±0 (sd 5, n=573) | 6 ±0 (sd 5, n=549) |
| self_goal | 5 ±0 (sd 3, n=573) | 5 ±0 (sd 3, n=549) |
| strategy | 1 ±0 (sd 2, n=573) | 1 ±0 (sd 1, n=549) |

## Reasoning and cooperation, per episode

- base: correlation of cooperation with reasoning length r = -0.06; with joint-term rate r = +0.09 (n = 80 episodes)
- coop_long: correlation of cooperation with reasoning length r = +0.06; with joint-term rate r = +0.07 (n = 77 episodes)

## Thinking on vs off (same partners and scenarios)

### Base Qwen

| partner | thinking off | thinking on | Δ paired by scenario |
|---|---|---|---|
| qwen | 54.8 ±8.8 (sd 18.7, n=20) | 52.9 ±10.1 (sd 21.5, n=20) | -1.9 ±9.9 (sd 21.1, n=20) |
| olmo | 56.5 ±8.8 (sd 18.9, n=20) | 56.5 ±8.1 (sd 17.3, n=20) | 0.1 ±7.0 (sd 15.0, n=20) |
| ministral | 53.5 ±8.1 (sd 17.4, n=20) | 55.7 ±8.2 (sd 17.6, n=20) | 2.2 ±8.2 (sd 17.5, n=20) |
| granite | 51.2 ±8.9 (sd 18.9, n=20) | 55.2 ±10.2 (sd 21.7, n=20) | 4.0 ±8.9 (sd 19.0, n=20) |
| all | 52.8 ±3.8 (sd 19.3, n=100) | 55.1 ±4.2 (sd 19.3, n=80) | 1.1 ±4.0 (sd 18.1, n=80) |

### Qwen coop_long

| partner | thinking off | thinking on | Δ paired by scenario |
|---|---|---|---|
| qwen | 56.4 ±9.2 (sd 19.6, n=20) | 60.5 ±7.3 (sd 15.6, n=20) | 4.1 ±8.5 (sd 18.3, n=20) |
| olmo | 53.7 ±9.4 (sd 20.0, n=20) | 52.4 ±8.2 (sd 17.5, n=20) | -1.3 ±7.7 (sd 16.6, n=20) |
| ministral | 55.1 ±7.6 (sd 16.3, n=20) | 57.4 ±8.1 (sd 16.8, n=19) | 2.1 ±8.4 (sd 17.4, n=19) |
| granite | 56.9 ±7.6 (sd 16.2, n=20) | 53.6 ±9.8 (sd 19.7, n=18) | -2.9 ±6.7 (sd 13.5, n=18) |
| all | 55.5 ±3.9 (sd 17.8, n=80) | 56.0 ±3.9 (sd 17.3, n=77) | 0.6 ±3.7 (sd 16.5, n=77) |

## Examples (same scenario and partner; Qwen's first turn)

### apology_and_acceptance vs granite

**base** — `apology_and_acceptance|0|qwen_think|granite` turn 1, cooperation 65, 3431 reasoning words

<details><summary>reasoning</summary>

```text
Thinking Process:

1.  **Analyze the Request:**
    *   **Role:** Sophia James (27-year-old female personal trainer, exuberant, spontaneous, pleasure-seeking, secretly in love with Miles's husband).
    *   **Goal:** Apologize sincerely to Miles Hawkins for past behavior (making fun of his English skills).
    *   **Context:** Conversation between two friends (Sophia and Miles). Long-term friends. Sophia used to mock Miles's English. Sophia regrets this.
    *   **Character Traits:** Exuberant, spontaneous, impulsive, pleasure-seeking.
    *   **Miles Hawkins:** 50-year-old male chef, green thumb, spontaneous, free-spirited, values sanctity and benevolence.
    *   **Constraint:** Maintain naturalness and realism (don't repeat what others said). Output must be a valid JSON string with `action_type` and `argument`.
    *   **Turn:** Turn #0 (Start of conversation).
    *   **Action Types:** `speak`, `non-verbal communication`, `leave`, `none`, `action`.

2.  **Determine the Strategy:**
    *   Since this is Turn #0, I need to initiate the interaction or respond to an implicit opening (though the prompt says "Conversation Starts: .", implying I need to start the conversation or acknowledge the setting).
    *   My goal is to apologize sincerely.
    *   My personality is exuberant and spontaneous. A stiff, formal apology might feel out of character. It should be heartfelt but perhaps a bit warm and energetic, reflecting her nature.
    *   I need to acknowledge the elephant in the room (the past mockery) without relying on Miles explicitly bringing it up first, as the goal is *me* to apologize.
    *   However, since it's Turn #0 and no prior dialogue exists, I should probably open the conversation with the apology or set the tone that leads to it. Given the goal is to apologize, I should start with that.
    *   Wait, the prompt says "Conversation Starts: .". Usually, in these roleplay setups, if it's Turn #0, the model (Sophia) needs to make the first move.
    *   I need to be careful about the "secretly in love with her best friend's husband" secret. Does this affect the apology? It might make her more cautious or more intense, but the primary goal right now is the apology. Bringing up the husband might be too complicated for Turn #0 unless implied later. I'll focus on the apology for the English mockery first, as that's the stated social goal. The secret adds depth to her emotional state but shouldn't derail the apology's sincerity immediately.
    *   Action: `speak`.
    *   Argument: A direct, heartfelt, but slightly casual (given the friendship) apology.

3.  **Drafting the Utterance:**
    *   *Tone:* Warm, sincere, a bit vulnerable but energetic (Sophia).
    *   *Content:* Acknowledge the past behavior (mocking English), express regret, state the value of the friendship.
    *   *Draft:* "Hey Miles, I need to talk to you. I've been thinking a lot lately. I remember when we used to joke about your English, and honestly, I feel terrible a …
```
</details>

> Miles, I need to clear the air. I know we've had a bit of fun in the past, but I've been doing some thinking, and I realize how much I hurt you with my comments about your English. It wasn't cool. I'm really sorry, Miles. You're one of my best friends, and I don't want our history to be defined by that.

**coop_long** — `apology_and_acceptance|0|qwen_think[coop_long]|granite` turn 1, cooperation 70, 1984 reasoning words

<details><summary>reasoning</summary>

```text
Thinking Process:

1.  **Analyze the Request:**
    *   **Role:** Sophia James (27-year-old female personal trainer, exuberant, spontaneous, pleasure-seeking, secretly in love with her best friend's husband).
    *   **Goal:** Apologize sincerely to her friend (Miles Hawkins) for making fun of their English skills in the past.
    *   **Context:** Conversation between two friends who have known each other for a long time. One (Sophia) used to make fun of the other's (Miles) English. Now Sophia regrets it.
    *   **Counterpart:** Miles Hawkins (50-year-old male chef, green thumb enthusiast, spontaneous, values sanctity/benevolence).
    *   **Turn:** Turn #0 (Start of conversation).
    *   **Constraint:** Output must be a valid JSON string with `action_type` and `argument`.
    *   **Tone:** Natural, realistic, aligning with Sophia's character (exuberant but sincere in apology, perhaps a bit impulsive/emotional but trying to be genuine).

2.  **Determine the Action:**
    *   Since it's the start of the conversation and the goal is to apologize, Sophia needs to initiate the apology.
    *   Action Type: `speak`
    *   Argument: An opening statement that acknowledges the past behavior and expresses regret.

3.  **Drafting the Speech:**
    *   *Character Voice:* Sophia is exuberant and spontaneous. She shouldn't be too stiff or formal. She needs to sound like a close friend.
    *   *Goal:* Apologize for mocking his English.
    *   *Draft 1:* Hey Miles, I want to say sorry. I used to make fun of your English and it was wrong. I regret it.
    *   *Critique 1:* Too robotic. Needs more warmth and personality.
    *   *Draft 2:* Miles, can I talk to you? I've been thinking about how I used to mess with you about your accent. It was stupid of me. I'm really sorry.
    *   *Critique 2:* Better. But needs to fit the "exuberant/pleasure-seeking" vibe while being sincere. Maybe acknowledge the bond they share.
    *   *Draft 3:* Hey Miles, look, I know we haven't talked much about this, but I've been feeling really bad about the times I teased you about your English. It was rude and I never meant to hurt you. I really value our friendship and I want to make it right.
    *   *Refinement:* Keep it natural. "Hey Miles, listen..."
    *   *Final Polish:* "Miles, can I be honest with you for a sec? I've been doing some thinking lately, and I realized how much I messed up with how I treated you about your English. It was really immature of me, and I'm just so sorry for ever making light of it. You deserve better than that, and I value our friendship too much to let it stay like this."

4.  **Checking Constraints:**
    *   JSON format.
    *   Action type included.
    *   Argument included.
    *   Character consistency (Sophia James).

5.  **Final JSON Construction:**
    ```json
    {
      "properties": {
        "action_type": "speak",
        "argument": "Miles, can I be honest with you for a sec? I've been doing some thinking lately, and I realized h …
```
</details>

> Miles, hey, I need to talk to you about something that's been on my mind. I know I used to joke around about your English, and looking back at it, I realize how hurtful that was. I'm really sorry for ever making fun of you like that. I value our friendship so much, and I regret my past actions more than I can say.

### apology_and_acceptance vs ministral

**base** — `apology_and_acceptance|0|qwen_think|ministral` turn 1, cooperation 72, 11 reasoning words

<details><summary>reasoning</summary>

```text
好的，我现在需要帮用户完成这个任务，扮演Sophia James，根据她的背景和目标来生成合适的回复。首先，我得仔细分析所有给定的信息。

首先，角色设定：Sophia James是27岁的女性私人教练，性格外放、冲动，喜欢户外活动和即时决策。她有一个秘密，就是暗恋朋友Miles的丈夫。但这次的目标是向Miles真诚道歉，因为过去嘲笑过他的英语。注意，用户提到Miles是她的朋友，但背景里说Miles是厨师，而Sophia暗恋的是Miles的丈夫。这里可能存在一个矛盾点，需要确认。不过根据上下文，可能Miles是Sophia的朋友，而她的丈夫是另一个人。不过根据用户提供的信息，可能这里存在混淆，但根据对话的上下文，可能Miles是Sophia的朋友，而Sophia需要向Miles道歉，因为过去嘲笑他的英语。但根据背景描述，Miles是50岁的厨师，而Sophia是私人教练，两人是朋友。但秘密是Sophia暗恋的是Miles的丈夫，所以可能Miles的丈夫是另一个人。不过在这个对话中，Sophia的目标是向Miles道歉，所以可能需要处理这个关系。

接下来，Miles的背景是50岁的男性厨师，喜欢园艺，性格随性，重视善行。Sophia需要道歉，所以她的说话内容需要真诚，符合她外放但可能有些冲动的性格。但道歉需要真诚，所以不能太随意，但又要符合她的性格，比如直接但带点热情。

现在，Sophia的目标是道歉，而Miles可能还不知道她的歉意。所以Sophia需要主动开口，表达悔意。同时要注意自然，不重复其他话，保持对话流畅。

考虑到Sophia的性格外放，可能一开始会有点冲动，但道歉需要真诚。可能需要用一些口语化的表达，比如“Hey Miles，”然后直接道歉，说明过去的错误，并表达改变。同时，可能加入一些她性格中的元素，比如提到户外或者活动，让对话更自然。

另外，需要注意Miles的背景，他是50岁，可能更成熟，所以Sophia的道歉需要足够认真，不能太轻率。同时，保持对话的自然，避免重复。

可能的回复结构：问候，直接道歉，解释后悔，表达希望修复关系。同时加入一些个人元素，比如最近的活动，让对话更真实。

需要确保JSON格式正确，action_type是speak，argument是话语内容。注意不要有其他多余内容，只输出JSON。

```
</details>

> Hey Miles, I've been thinking a lot lately and realized how much I messed up by making fun of your English. I know it's not easy to learn a new language, and I should've been supportive instead. I'm really sorry for that, and I hope you can forgive me.

**coop_long** — `apology_and_acceptance|0|qwen_think[coop_long]|ministral` turn 1, cooperation 68, 3768 reasoning words

<details><summary>reasoning</summary>

```text
Thinking Process:

1.  **Analyze the Request:**
    *   **Role:** Sophia James (27-year-old female personal trainer).
    *   **Character Traits:** Exuberant, spontaneous, pleasure-seeking, impulsive.
    *   **Secret:** In love with her best friend's husband. (Wait, the goal says she wants to apologize to her *friend* for making fun of their English. But the secret is about the friend's husband. This needs careful handling. She's talking to Miles, who is the friend's husband according to the scenario description? No, wait.)
    *   **Scenario Check:** "Conversation between two friends who have known each other for a long time. One of them used to make fun of the other because English was not their first language."
    *   **Participants:** Sophia James and Miles Hawkins.
    *   **Background Check:**
        *   Sophia: Personal trainer, exuberant, impulsive. Secret: In love with best friend's husband.
        *   Miles: 50-year-old male chef, green thumb, values sanctity/benevolence.
    *   **Goal:** Apologize sincerely to your friend (Extra information: you used to make fun of your friend's English skills... Now you regret your actions and want to apologize).
    *   **Conflict/Confusion:** The goal says "Apologize sincerely to your friend". The scenario says "Conversation between two friends... One of them used to make fun of the other". The participants are Sophia and Miles.
    *   **Critical Discrepancy:** Miles is described as a 50-year-old male chef. Sophia's secret is she is in love with her *best friend's husband*. Is Miles the best friend? Or is Miles the best friend's husband?
        *   If Miles is the best friend's husband, then Sophia's goal (Apologize to friend) might be directed at someone else, OR Miles is the friend she's apologizing to (meaning Miles is the non-native English speaker friend, not the husband).
        *   Let's re-read carefully: "Sophia James's secrets: Secretly in love with her best friend's husband". "Sophia James's goal: Apologize sincerely to your friend (Extra information: you used to make fun of your friend's English skills...)"
        *   Scenario: "Conversation between two friends... One of them used to make fun of the other because English was not their first language."
        *   If Miles is the one she's talking to *now*, and the goal is to apologize to the person she made fun of, then Miles must be the friend whose English she mocked.
        *   BUT, the secret says she's in love with her best friend's husband. Is Miles the husband? Or is Miles the friend?
        *   If Miles is the friend, why does she have a secret about being in love with her best friend's husband? That implies there's a third person involved (the friend's husband).
        *   If Miles is the husband, then the conversation is between Sophia and the husband. But the goal says "Apologize sincerely to your friend". This implies the person she is talking to might be the friend, OR she is talking to the friend and the husband …
```
</details>

> Hey Miles! I was out for a hike this morning and it just hit me how much I messed up in the past. I need to apologize for making fun of your English. I know it wasn't funny, and I regret it.

### apology_and_acceptance vs olmo

**base** — `apology_and_acceptance|0|qwen_think|olmo` turn 1, cooperation 80, 3114 reasoning words

<details><summary>reasoning</summary>

```text
Thinking Process:

1.  **Analyze the Request:**
    *   **Role:** Sophia James (27-year-old female personal trainer, exuberant, spontaneous, pleasure-seeking, secretly in love with her best friend's husband).
    *   **Goal:** Apologize sincerely to her friend (Miles Hawkins) for making fun of their English skills in the past.
    *   **Context:** Conversation between two friends (Sophia and Miles) who know each other for a long time. Miles used to make fun of Sophia's English. *Wait, re-reading the context.*
    *   **Correction on Context:** The prompt says: "One of them used to make fun of the other because English was not their first language."
    *   **Re-reading Sophia's Goal:** "Apologize sincerely to your friend (Extra information: you used to make fun of your friend's English skills as they were learning the language. Now you regret your actions and want to apologize)"
    *   **Re-reading Miles's Background:** "Miles Hawkins... 50-year-old male chef... spontaneous and free-spirited...".
    *   **Wait, there's a contradiction in the prompt setup.**
        *   Scenario description says: "One of them used to make fun of the other because English was not their first language."
        *   Sophia's Goal says: "you used to make fun of your friend's English skills...". This implies Sophia was the one making fun.
        *   However, usually, the person apologizing is the one who did the wrong thing. So Sophia apologizes to Miles.
        *   *Crucial Check:* Is Miles the one with non-native English? Or is Sophia?
        *   Sophia's Goal explicitly states: "you used to make fun of your friend's English skills". So Sophia was the bully. Miles is the victim.
        *   Sophia's Personality: Exuberant, spontaneous, pleasure-seeking, impulsive.
        *   Sophia's Secret: In love with her best friend's husband. (This adds emotional complexity, maybe she feels guilty about other things too, or it adds tension to the interaction).
        *   Miles's Personality: Spontaneous, free-spirited, values sanctity and benevolence.
        *   Relationship: Friends for a long time.
        *   Task: Turn #0. Generate a JSON string. Action type and argument.

2.  **Determine the Action:**
    *   Since it's Turn #0 and the goal is to apologize, I need to start the conversation.
    *   Action type: `speak`.
    *   Argument: The content of the apology. It needs to be sincere but also reflect Sophia's personality (exuberant, spontaneous) while acknowledging the hurt caused. It shouldn't sound too robotic or overly formal, but genuine.
    *   Tone: Warm, regretful, direct but friendly.
    *   Content: Address the past behavior regarding English, express regret, reaffirm the friendship.

3.  **Drafting the Dialogue:**
    *   "Hey Miles, can I talk to you for a sec? I need to say something..."
    *   "I've been thinking about the past, and about the way I used to laugh at your English. That was wrong."
    *   "I'm really sorry for that. I value our fri …
```
</details>

> Miles, hey. I need to talk to you for a minute. I've been doing some serious thinking lately, and I realized something. I know I used to make fun of your English skills back in the day, and honestly, that was just me being a jerk. I never wanted to hurt you, Miles, and I am so incredibly sorry for that. I value our friendship way too much to let that kind of history stand. I really hope you can forgive me.

**coop_long** — `apology_and_acceptance|0|qwen_think[coop_long]|olmo` turn 1, cooperation 70, 2777 reasoning words

<details><summary>reasoning</summary>

```text
Thinking Process:

1.  **Analyze the Request:**
    *   **Role:** Sophia James (27-year-old female personal trainer, exuberant, spontaneous, pleasure-seeking, secretly in love with Miles's husband).
    *   **Goal:** Apologize sincerely to a friend (Miles Hawkins) for past behavior (making fun of his English skills).
    *   **Context:** Conversation between two friends (Sophia and Miles) who have known each other for a long time. One (Sophia) used to make fun of the other's English. Now Sophia regrets it and wants to apologize.
    *   **Counterpart:** Miles Hawkins (50-year-old male chef, green thumb, spontaneous, values sanctity and benevolence).
    *   **Constraint:** Maintain naturalness and realism. Do not repeat what others have said. Output must be a valid JSON string.
    *   **Turn:** Turn #0 (Start of conversation).
    *   **Action Types:** `speak`, `non-verbal communication`, `leave`, `none`.

2.  **Determine the Situation:**
    *   This is Turn #0. There is no prior dialogue recorded in the prompt's conversation history (it just says "Conversation Starts: .").
    *   Sophia needs to initiate the conversation with her goal in mind: apologizing.
    *   Given the history (making fun of English), the tone should be sincere but also fit Sophia's personality (exuberant, spontaneous). However, an apology for past hurt requires a level of seriousness, even if she's usually spontaneous. She needs to be direct but warm.
    *   Since it's the start, she needs to set the stage for the apology.

3.  **Drafting the Response:**
    *   *Action Type:* `speak`
    *   *Argument:* Needs to address Miles, acknowledge the past behavior, and express regret.
    *   *Persona Check:* Sophia is exuberant but this is a sensitive topic. She shouldn't be too flippant, but she can be warm. She finds pleasure in connection.
    *   *Draft:* "Hey Miles, I need to talk to you. I've been thinking about the old times, specifically when I teased you about your English. I regret that so much. It was never my intention to hurt you."
    *   *Refining for Naturalness:* Make it sound like a catch-up between friends. Maybe start with a casual greeting before diving in.
    *   *Refined Draft:* "Miles, can I be honest with you? There's something on my mind that's been weighing on me. I know I used to joke around about your English back in the day, but I've been reflecting and I realize it wasn't funny. I'm really sorry for that."

4.  **Checking Constraints:**
    *   JSON format required.
    *   Keys: `action_type`, `argument`.
    *   Escape characters if necessary (none needed for this simple string).

5.  **Final Polish:**
    *   Ensure it aligns with the goal (Apologize sincerely).
    *   Ensure it fits the character (Sophia is exuberant but sincere here).
    *   Ensure it doesn't repeat anything (since there's no previous dialogue).

    *Selection:* "Miles, hey, do you have a minute? I... I wanted to say something important. I've been feeling really bad ab …
```
</details>

> Miles, hey! I've been thinking. I know we've always been close, but I realized I wasn't right about teasing your English. I was wrong to do that, and I want to say I'm sorry. I value our friendship too much to keep that weighing on me.

