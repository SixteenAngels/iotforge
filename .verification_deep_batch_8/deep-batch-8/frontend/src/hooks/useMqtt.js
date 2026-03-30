import { useEffect, useRef } from "react";
import mqtt from "mqtt";

const BROKER_URL = import.meta.env.VITE_MQTT_WS_URL || "ws://localhost:9001";
let sharedClient = null;
const subscribers = new Map();

function getClient() {
  if (!sharedClient || sharedClient.disconnected) {
    sharedClient = mqtt.connect(BROKER_URL);
    sharedClient.on("message", (topic, buf) => {
      try {
        const payload = JSON.parse(buf.toString());
        subscribers.forEach((cb, filter) => {
          if (topicMatchesFilter(topic, filter)) cb(topic, payload);
        });
      } catch {}
    });
  }
  return sharedClient;
}

function topicMatchesFilter(topic, filter) {
  const tp = topic.split("/");
  const fp = filter.split("/");
  return fp.every((seg, i) => seg === "+" || seg === "#" || seg === tp[i]) && tp.length >= fp.length;
}

export function useMqtt(topicFilter, onMessage) {
  const cbRef = useRef(onMessage);
  cbRef.current = onMessage;

  useEffect(() => {
    const client = getClient();
    client.subscribe(topicFilter);
    const key = `${topicFilter}-${Math.random()}`;
    subscribers.set(key, (...args) => cbRef.current(...args));
    return () => {
      subscribers.delete(key);
      client.unsubscribe(topicFilter);
    };
  }, [topicFilter]);
}
