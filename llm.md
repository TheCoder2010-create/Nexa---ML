Currently, CEval works by receiving evaluation requests after an application has already communicated with an LLM. This requires the application developer to remember to send the data to your CEval instance.

An LLM Gateway would change this by becoming the central point of contact for all LLM interactions.

Here’s a breakdown of why adding an LLM Gateway is a powerful idea:

This is the most important benefit for this project. By routing all LLM traffic through a gateway, you can make evaluation automatic. The gateway would call the LLM, get the response, and then immediately and automatically submit the prompt/response pair to the CEval evaluation service in the background. This ensures 100% of your LLM traffic is tracked and evaluated without any extra effort from developers.

A gateway provides a single, consistent API endpoint for your developers, regardless of which underlying LLM is being used (OpenAI, Gemini, Anthropic, etc.). You could switch from GPT-4 to a new Gemini model with a simple configuration change in the gateway, without any of your user-facing applications needing to change their code.

The gateway is the perfect place to monitor costs, enforce budgets, and implement rate limiting across all your applications. You can also add caching to store the results of common prompts, which drastically reduces both latency and cost by avoiding redundant calls to the LLM.

Instead of every application storing its own LLM API keys, the gateway can manage all secret keys securely in one place. Applications authenticate with the gateway, and the gateway handles the secure communication with the LLM providers.

A sophisticated gateway can intelligently route requests to different models based on the prompt's content, complexity, or cost. For example, you could route simple queries to a cheaper model and complex ones to a more powerful model. This is also ideal for A/B testing new models to see how they perform before rolling them out widely.

In short, adding a gateway would transform CEval from a passive monitoring tool into an active, indispensable part of the LLM infrastructure, providing control, security, and guaranteed oversight.

Would you like me to start scaffolding this out? I can create a new directory and a basic FastAPI file for our new LLM Gateway service.