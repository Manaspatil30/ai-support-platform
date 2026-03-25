import enum


class UserRole(str, enum.Enum):
    admin = "admin"
    support_agent = "support_agent"
    customer = "customer"


class DocumentStatus(str, enum.Enum):
    uploaded = "uploaded"
    processing = "processing"
    indexed = "indexed"
    failed = "failed"


class MessageRole(str, enum.Enum):
    system = "system"
    user = "user"
    assistant = "assistant"
    support_agent = "support_agent"


class TicketStatus(str, enum.Enum):
    open = "open"
    in_progress = "in_progress"
    resolved = "resolved"


class FeedbackValue(str, enum.Enum):
    positive = "positive"
    negative = "negative"
