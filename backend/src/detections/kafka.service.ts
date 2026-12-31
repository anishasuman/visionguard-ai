/*
 * Beginner note (Anisha):
 * Kafka is a message system. After every detection, my backend
 * publishes a small "detection.completed" event to Kafka.
 * Later, an alert service or analytics service can read these events
 * without slowing down my main API. Kafka is optional for local runs:
 * it only turns on when KAFKA_ENABLED=true.
 */

import { Injectable, Logger, OnModuleDestroy } from '@nestjs/common';
import { Kafka, Producer } from 'kafkajs';

/**
 * Publishes a "detection.completed" event after every analysis.
 * Disabled by default for beginners: set KAFKA_ENABLED=true when Kafka
 * is running (docker compose does this for you).
 */
@Injectable()
export class KafkaService implements OnModuleDestroy {
  private readonly logger = new Logger(KafkaService.name);
  private producer: Producer | null = null;

  private async getProducer(): Promise<Producer | null> {
    if (process.env.KAFKA_ENABLED !== 'true') return null;
    if (!this.producer) {
      const kafka = new Kafka({
        clientId: 'visionguard-backend',
        brokers: [process.env.KAFKA_BROKER ?? 'localhost:9092'],
      });
      this.producer = kafka.producer();
      await this.producer.connect();
    }
    return this.producer;
  }

  async publishDetection(event: Record<string, unknown>): Promise<void> {
    try {
      const producer = await this.getProducer();
      if (!producer) return;
      await producer.send({
        topic: 'detection.completed',
        messages: [{ value: JSON.stringify(event) }],
      });
    } catch (error) {
      // A Kafka failure should not fail the user's detection request.
      this.logger.warn(`Kafka publish skipped: ${String(error)}`);
    }
  }

  async onModuleDestroy(): Promise<void> {
    await this.producer?.disconnect().catch(() => undefined);
  }
}
