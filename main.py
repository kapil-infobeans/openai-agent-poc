import openai
import json
import os
import datetime

# ----------------------------
# Configure your OpenAI API key
# ----------------------------
openai.api_key = "YOUR_OPENAI_API_KEY"  # Replace with your key

# ----------------------------
# Persistent memory file
# ----------------------------
MEMORY_FILE = "agent_memory.json"

def load_memory():
    if os.path.exists(MEMORY_FILE):
        with open(MEMORY_FILE, "r") as f:
            return json.load(f)
    return []

def save_memory(memory):
    with open(MEMORY_FILE, "w") as f:
        json.dump(memory, f, indent=2)

# ----------------------------
# Practical AI Agent
# ----------------------------
class PracticalAIAgent:
    def __init__(self, name="MyAgent"):
        self.name = name
        self.memory = load_memory()  # load persistent memory

    def add_to_memory(self, role, content):
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.memory.append({"role": role, "content": content, "timestamp": timestamp})
        # Keep memory manageable
        if len(self.memory) > 50:
            self.memory.pop(0)
        save_memory(self.memory)

    def perform_task(self, instruction):
        instruction_lower = instruction.lower()

        # Task 1: simple calculations
        if "calculate" in instruction_lower:
            try:
                expression = instruction_lower.replace("calculate", "").strip()
                result = eval(expression)
                return f"The result is: {result}"
            except Exception:
                return "Sorry, I couldn't calculate that."

        # Task 2: save notes or to-do items
        if "remember" in instruction_lower or "note" in instruction_lower:
            note = instruction.replace("remember", "").replace("note", "").strip()
            self.add_to_memory("system", f"Note: {note}")
            return f"✅ Note saved: {note}"

        # Task 3: list notes
        if "list notes" in instruction_lower or "show notes" in instruction_lower:
            notes = [m["content"] for m in self.memory if m["role"] == "system"]
            if notes:
                return "\n".join([f"- {n}" for n in notes])
            else:
                return "No notes found."

        # Task 4: default AI response
        return self.ask_openai(instruction)

    def ask_openai(self, instruction):
        messages = [{"role": "system", "content": f"You are a helpful AI agent named {self.name}."}]
        messages.extend([{"role": m["role"], "content": m["content"]} for m in self.memory[-20:]])
        messages.append({"role": "user", "content": instruction})

        try:
            response = openai.ChatCompletion.create(
                model="gpt-4",
                messages=messages,
                max_tokens=200
            )
            answer = response['choices'][0]['message']['content'].strip()
            self.add_to_memory("user", instruction)
            self.add_to_memory("assistant", answer)
            return answer
        except Exception as e:
            return f"Error: {str(e)}"

# ----------------------------
# Run the Agent
# ----------------------------
agent = PracticalAIAgent()

print("Practical AI Agent (type 'exit' to quit)")
while True:
    user_input = input("You: ")
    if user_input.lower() in ["exit", "quit"]:
        print("Exiting AI Agent...")
        break
    response = agent.perform_task(user_input)
    print(f"{agent.name}: {response}")
