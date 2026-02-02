import pygame
import time
import math

# =====================================================
# ================== ENVIRONMENT ======================
# =====================================================
class VillageEnvironment:
    """
    Thế giới bên ngoài agent (objective world)
    """
    def __init__(self):
        self.food = 10
        self.weather = "sunny"

    def observe(self):
        """
        Agent chỉ được NHÌN, không sửa trực tiếp
        """
        return {
            "food": self.food,
            "weather": self.weather
        }

    def update_weather(self, day):
        self.weather = "rainy" if day % 3 == 0 else "sunny"

    def apply_action(self, action):
        """
        Thế giới phản ứng lại hành động agent
        """
        if action == "farm":
            self.food += 5 if self.weather == "sunny" else 2
        elif action == "eat":
            self.food -= 1


# =====================================================
# ================= INTERNAL STATE ====================
# =====================================================
class InternalState:
    """
    Trạng thái NỘI TẠI của agent (subjective)
    """
    def __init__(self):
        self.hunger = 5
        self.energy = 10
        self.current_task = "idle"


# =====================================================
# ==================== BELIEF =========================
# =====================================================
class Belief:
    """
    Mô hình thế giới BÊN TRONG agent
    (agent không tin tuyệt đối môi trường)
    """
    def __init__(self):
        self.estimated_food = 0
        self.last_weather = "unknown"


# =====================================================
# ==================== MEMORY =========================
# =====================================================
class Memory:
    """
    Bộ nhớ có vòng đời & ngữ nghĩa
    """
    def __init__(self):
        self.short_term = []
        self.long_term = []

    def remember(self, thought):
        self.short_term.append(thought)
        if len(self.short_term) > 5:
            self.long_term.append(self.short_term.pop(0))

    def recall_last(self):
        if self.short_term:
            return self.short_term[-1]
        return ""


# =====================================================
# ==================== AGENT ==========================
# =====================================================
class VillageAgent:
    """
    Modern AI Agent Core (no LLM yet)
    """
    def __init__(self):
        self.goal = "survive"

        self.state = InternalState()
        self.belief = Belief()
        self.memory = Memory()

        self.thought = ""
        self.plan = ""
        self.action = "idle"

    def perceive(self, env_obs):
        """
        Chuyển perception → belief
        """
        self.belief.estimated_food = env_obs["food"]
        self.belief.last_weather = env_obs["weather"]

        # thời gian trôi → đói tăng
        self.state.hunger += 1

    def think(self):
        """
        Suy luận (deliberation)
        """
        last_memory = self.memory.recall_last()

        self.thought = (
            f"I'm hungry (level {self.state.hunger}). "
            f"I believe food stock is {self.belief.estimated_food}. "
        )

        if last_memory:
            self.thought += f"I remember that I thought: '{last_memory}'. "

        if self.state.hunger > 7:
            self.thought += "If I don't act, I may starve."
        else:
            self.thought += "Situation is stable."

        self.memory.remember(self.thought)

    def plan_action(self):
        """
        Lập kế hoạch (strategy-level)
        """
        if self.state.hunger > 7:
            self.plan = "Go to farm to secure food"
        else:
            self.plan = "Eat food and rest"

    def decide(self):
        """
        Chuyển plan → action cụ thể
        """
        if "farm" in self.plan.lower():
            self.action = "farm"
        else:
            self.action = "eat"

        self.state.current_task = self.action
        return self.action


# =====================================================
# ================== RENDER AGENT =====================
# =====================================================
class RenderAgent:
    """
    Phần thể xác (body) của agent
    """
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.speed = 2
        self.target = None

    def set_target(self, pos):
        self.target = pos

    def update(self):
        if not self.target:
            return True

        tx, ty = self.target
        dx = tx - self.x
        dy = ty - self.y
        dist = math.hypot(dx, dy)

        if dist < 2:
            self.target = None
            return True
        else:
            self.x += self.speed * dx / dist
            self.y += self.speed * dy / dist
            return False

    def draw(self, screen):
        pygame.draw.rect(screen, (255, 224, 189), (self.x, self.y, 20, 30))
        pygame.draw.circle(screen, (255, 224, 189),
                           (int(self.x + 10), int(self.y - 5)), 6)


# =====================================================
# ====================== GUI ==========================
# =====================================================
class VillageGUI:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((600, 600))
        pygame.display.set_caption("Modern AI Agent – Pixel Village")
        self.font = pygame.font.SysFont("consolas", 14)
        self.clock = pygame.time.Clock()

        self.farm_pos = (140, 140)
        self.house_pos = (440, 140)

    def draw_map(self):
        pygame.draw.rect(self.screen, (139, 69, 19), (50, 50, 200, 200))   # Farm
        pygame.draw.rect(self.screen, (178, 34, 34), (350, 50, 200, 200)) # House
        pygame.draw.ellipse(self.screen, (30, 144, 255), (80, 380, 160, 100)) # Lake
        pygame.draw.rect(self.screen, (218, 165, 32), (350, 350, 200, 200)) # Market

    def draw_agent_thought(self, agent, render_agent):
        bubble = self.font.render(agent.thought, True, (0, 0, 0))
        rect = bubble.get_rect()
        rect.topleft = (render_agent.x - 20, render_agent.y - 45)
        pygame.draw.rect(self.screen, (255, 255, 255), rect.inflate(6, 6))
        self.screen.blit(bubble, rect)

    def draw_info(self, env, agent, day):
        texts = [
            f"Day: {day}",
            f"Food: {env.food}",
            f"Weather: {env.weather}",
            f"Hunger: {agent.state.hunger}",
            f"Task: {agent.state.current_task}"
        ]
        for i, t in enumerate(texts):
            self.screen.blit(self.font.render(t, True, (0, 0, 0)), (10, 10 + i * 18))

    def render(self, env, agent, render_agent, day):
        bg = (144, 238, 144) if env.weather == "sunny" else (170, 170, 170)
        self.screen.fill(bg)

        self.draw_map()
        render_agent.draw(self.screen)
        self.draw_agent_thought(agent, render_agent)
        self.draw_info(env, agent, day)

        pygame.display.flip()
        self.clock.tick(60)


# =====================================================
# ================= CONTROL LOOP ======================
# =====================================================
def run_simulation(days=20):
    env = VillageEnvironment()
    agent = VillageAgent()
    gui = VillageGUI()
    body = RenderAgent(300, 300)

    for day in range(1, days + 1):
        env.update_weather(day)

        agent.perceive(env.observe())
        agent.think()
        agent.plan_action()
        action = agent.decide()

        if action == "farm":
            body.set_target(gui.farm_pos)
        else:
            body.set_target(gui.house_pos)

        arrived = False
        while not arrived:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    return
            arrived = body.update()
            gui.render(env, agent, body, day)

        env.apply_action(action)
        time.sleep(0.4)

        if env.food <= 0:
            print("Village has starved.")
            break

    pygame.quit()


run_simulation()
