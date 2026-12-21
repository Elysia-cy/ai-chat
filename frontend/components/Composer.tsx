"use client";

import { useState, type KeyboardEvent } from "react";

interface Props {
  loading: boolean;
  onSend: (text: string) => void;
  onStop: () => void;
}

export function Composer({ loading, onSend, onStop }: Props) {
  const [text, setText] = useState("");

  const submit = () => {
    if (loading || !text.trim()) return;
    onSend(text);
    setText("");
  };

  const onKeyDown = (e: KeyboardEvent<HTMLTextAreaElement>) => {
    // isComposing：中文输入法选词时按回车不应发送
    if (e.key === "Enter" && !e.shiftKey && !e.nativeEvent.isComposing) {
      e.preventDefault();
      submit();
    }
  };

  return (
    <div className="composer">
      <textarea
        value={text}
        rows={1}
        placeholder="输入消息，Enter 发送，Shift+Enter 换行"
        onChange={(e) => setText(e.target.value)}
        onKeyDown={onKeyDown}
      />
      {loading ? (
        <button onClick={onStop}>停止</button>
      ) : (
        <button onClick={submit} disabled={!text.trim()}>发送</button>
      )}
    </div>
  );
}