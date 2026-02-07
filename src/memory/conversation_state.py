class ConversationState:
    def __init__(self):
        self.state = {
            "template": None,
            "facts": {},
            "assumptions": []
        }

    def update(self, key, value):
        self.state[key] = value

    def get(self):
        return self.state