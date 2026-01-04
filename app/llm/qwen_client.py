import ollama

class QwenClient:
    def __init__(self, model="qwen2.5:7b-instruct"):
        self.model = model

    def chat(self, prompt, system="You are a kitchen assistant."):
        res = ollama.chat(model=self.model, messages=[
            {'role': 'system', 'content': system},
            {'role': 'user', 'content': prompt}
        ])
        return res['message']['content']

    def get_embeddings(self, text):
        res = ollama.embeddings(model=self.model, prompt=text)
        return res['embedding']