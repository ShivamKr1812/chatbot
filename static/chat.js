const form = document.getElementById('chat-form');
const messagesContainer = document.getElementById('chat-messages');
const messageInput = document.getElementById('message-input');
const actionBtns = document.querySelectorAll('.action-btn');
const emojiBtn = document.querySelector('.emoji-btn');
const attachBtn = document.querySelector('.attach-btn');
const sendBtn = document.querySelector('.send-btn');

// Action buttons - set message when clicked
actionBtns.forEach(btn => {
  btn.addEventListener('click', () => {
    messageInput.value = btn.textContent.trim();
    messageInput.focus();
  });
});

// Emoji button
emojiBtn.addEventListener('click', (e) => {
  e.preventDefault();
  // Simple emoji picker - can be expanded
  const emojis = '😊😂❤️🎉🔥✨💯👍😍';
  const emoji = emojis[Math.floor(Math.random() * emojis.length)];
  messageInput.value += emoji;
  messageInput.focus();
});

// Attach button
attachBtn.addEventListener('click', (e) => {
  e.preventDefault();
  // Show attachment message
  addMessage('📎 Attachment feature coming soon', 'bot');
});

// Load chat history from localStorage on page load
function loadChatHistory() {
  const savedMessages = localStorage.getItem('chatHistory');
  if (savedMessages) {
    const messages = JSON.parse(savedMessages);
    messages.forEach(msg => {
      displayMessage(msg.text, msg.sender, msg.options);
    });
  }
}

// Save message to localStorage
function saveChatHistory(text, sender, options = null) {
  let messages = [];
  const savedMessages = localStorage.getItem('chatHistory');
  if (savedMessages) {
    messages = JSON.parse(savedMessages);
  }
  messages.push({ text, sender, options, timestamp: new Date().toISOString() });
  localStorage.setItem('chatHistory', JSON.stringify(messages));
}

// Clear chat history
function clearChatHistory() {
  localStorage.removeItem('chatHistory');
  messagesContainer.innerHTML = '';
}

// Display message without re-saving
function displayMessage(text, sender, options = null) {
  const messageEl = document.createElement('div');
  messageEl.className = `message message-${sender}`;

  const bubbleEl = document.createElement('div');
  bubbleEl.className = 'message-bubble';
  bubbleEl.textContent = text;

  messageEl.appendChild(bubbleEl);

  // Add options if provided (for bot messages)
  if (options && Array.isArray(options) && sender === 'bot') {
    const optionsContainer = document.createElement('div');
    optionsContainer.className = 'message-options';

    options.forEach(option => {
      const optionBtn = document.createElement('button');
      optionBtn.className = 'option-item';
      optionBtn.innerHTML = `<span>${option}</span><span class="option-arrow">›</span>`;
      
      optionBtn.addEventListener('click', () => {
        messageInput.value = option;
        messageInput.focus();
      });

      optionsContainer.appendChild(optionBtn);
    });

    messageEl.appendChild(optionsContainer);
  }

  messagesContainer.appendChild(messageEl);
  messagesContainer.scrollTop = messagesContainer.scrollHeight;
}

// Main form submission
form.addEventListener('submit', async (e) => {
  e.preventDefault();

  const message = messageInput.value.trim();
  if (!message) return;

  messageInput.value = '';
  messageInput.focus();

  addMessage(message, 'user');

  try {
    showTypingIndicator();

    const response = await fetch('/chat', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ message })
    });

    removeTypingIndicator();

    const data = await response.json();
    if (response.ok) {
      setTimeout(() => {
        // Check if reply should have options (simple heuristic)
        const hasOptions = data.reply && data.reply.includes('?');
        
        if (hasOptions) {
          // Generate contextual options based on the message
          const options = getContextualOptions(message);
          addMessage(data.reply, 'bot', options);
        } else {
          addMessage(data.reply, 'bot');
        }
      }, 300);
    } else {
      addMessage('Error: Failed to get response', 'bot');
    }
  } catch (error) {
    removeTypingIndicator();
    addMessage('Network error. Please try again.', 'bot');
  }
});

// Get contextual options based on user message
function getContextualOptions(message) {
  const msg = message.toLowerCase();
  
  if (msg.includes('offer') || msg.includes('special')) {
    return ['Men\'s Fashion', 'Woman\'s Special prices', 'Summer Special Offers'];
  } else if (msg.includes('fashion') || msg.includes('outfit')) {
    return ['Casual Wear', 'Formal Attire', 'Summer Collection'];
  } else if (msg.includes('collection')) {
    return ['New Arrivals', 'Trending Now', 'Best Sellers'];
  } else if (msg.includes('gift') || msg.includes('card')) {
    return ['$25 Gift Card', '$50 Gift Card', '$100 Gift Card'];
  }
  
  return [];
}

function addMessage(text, sender, options = null) {
  displayMessage(text, sender, options);
  saveChatHistory(text, sender, options);
}

function showTypingIndicator() {
  const messageEl = document.createElement('div');
  messageEl.className = 'message message-bot';
  messageEl.id = 'typing-indicator';

  const bubbleEl = document.createElement('div');
  bubbleEl.className = 'typing-indicator';

  for (let i = 0; i < 3; i++) {
    const dot = document.createElement('div');
    dot.className = 'typing-dot';
    bubbleEl.appendChild(dot);
  }

  messageEl.appendChild(bubbleEl);
  messagesContainer.appendChild(messageEl);

  messagesContainer.scrollTop = messagesContainer.scrollHeight;
}

function removeTypingIndicator() {
  const indicator = document.getElementById('typing-indicator');
  if (indicator) {
    indicator.remove();
  }
}

messageInput.focus();

// Load chat history when page loads
loadChatHistory();
