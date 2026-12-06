# ==============================
# 会话状态管理
# ==============================

# 保存当前会话的对话历史
conversation_history = []

# 保存当前会话加载的数据
current_df = None


def reset_session():
    """
    重置当前会话状态。
    """
    global conversation_history, current_df

    conversation_history = []
    current_df = None