# Research Summary: AI-Powered Todo Chatbot

## Decision: Google Gemini API Integration
**Rationale**: Google Gemini API provides a robust solution for natural language processing that works well with the existing Next.js frontend and FastAPI backend. It offers competitive pricing, good performance, and strong language understanding capabilities suitable for interpreting user commands for task management.
**Alternatives considered**:
- OpenAI GPT: Would require additional API costs and key management
- Self-hosted LLM: Would add complexity and infrastructure requirements
- Azure OpenAI: Would tie the solution to Azure ecosystem

## Decision: MCP Tools Architecture
**Rationale**: Using MCP (Model Context Protocol) tools allows us to create a clear separation between the AI agent and the actual task operations. This ensures that the AI can only perform actions we explicitly allow through well-defined tools, maintaining security and proper user isolation.
**Alternatives considered**:
- Direct API calls from AI: Would be less secure and harder to control
- Full natural language interpretation: Would be unreliable and potentially dangerous
- Predefined command set: Would be less flexible than natural language

## Decision: Conversation State Management
**Rationale**: Storing conversation history in the database ensures continuity across sessions and page refreshes while maintaining proper user isolation. Each conversation is tied to a specific user, preventing cross-user data leakage.
**Alternatives considered**:
- Client-side storage only: Would lose context on refresh or new device
- Server in-memory storage: Would lose context on server restarts
- Hybrid approach: More complex but potentially better performance

## Decision: JWT Token Propagation to MCP Tools
**Rationale**: Passing JWT tokens to MCP tools ensures that each tool call is properly authenticated and authorized, maintaining the same security model as other API endpoints. This preserves user isolation at the tool level.
**Alternatives considered**:
- Session-based authentication: Would require additional session management
- Tool-specific tokens: Would add complexity without clear benefits
- No authentication for tools: Would compromise security

## Decision: Frontend Chat Integration Pattern
**Rationale**: Integrating the chat interface as a component within the existing Next.js app allows for seamless user experience while maintaining the same authentication flow as other parts of the application. This approach reuses existing UI patterns and authentication state.
**Alternatives considered**:
- Standalone chat page: Would fragment the user experience
- Embedded iframe: Would complicate authentication and styling
- Separate React app: Would increase deployment complexity