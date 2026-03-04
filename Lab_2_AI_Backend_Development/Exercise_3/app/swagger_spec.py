OPENAPI_TEMPLATE = {
    "openapi": "3.0.3",
    "info": {
        "title": "Customer Support Ticket API",
        "version": "1.0.0",
        "description": "API implementing core customer support ticket workflows from PRD.",
    },
    "components": {
        "securitySchemes": {
            "bearerAuth": {
                "type": "http",
                "scheme": "bearer",
                "bearerFormat": "JWT",
            }
        }
    },
    "security": [{"bearerAuth": []}],
    "paths": {
        "/api/auth/register": {"post": {"summary": "Register user"}},
        "/api/auth/login": {"post": {"summary": "Login user"}},
        "/api/auth/me": {"get": {"summary": "Get current user"}},
        "/api/tickets": {
            "post": {"summary": "Create ticket"},
            "get": {"summary": "List tickets"},
        },
        "/api/tickets/{ticket_id}": {
            "get": {"summary": "Get ticket"},
            "put": {"summary": "Update ticket"},
            "delete": {"summary": "Delete ticket"},
        },
        "/api/tickets/{ticket_id}/assign": {"post": {"summary": "Assign ticket"}},
        "/api/tickets/{ticket_id}/status": {"put": {"summary": "Update status"}},
        "/api/tickets/{ticket_id}/priority": {"put": {"summary": "Update priority"}},
        "/api/tickets/{ticket_id}/comments": {
            "post": {"summary": "Add comment"},
            "get": {"summary": "List comments"},
        },
        "/api/tickets/{ticket_id}/history": {"get": {"summary": "Get ticket history"}},
        "/api/users": {"get": {"summary": "List users"}},
        "/api/users/{user_id}": {
            "get": {"summary": "Get user"},
            "put": {"summary": "Update user"},
        },
        "/api/agents": {"get": {"summary": "List agents"}},
        "/api/agents/{agent_id}/tickets": {"get": {"summary": "Get agent tickets"}},
        "/api/agents/{agent_id}/availability": {"put": {"summary": "Update agent availability"}},
    },
}
