/*
 * Beginner note (Anisha):
 * In NestJS, a module is like a box that groups related parts.
 * Here I register my controller (APIs) and my services (logic).
 */

import { Module } from '@nestjs/common';
import { DetectionsController } from './detections/detections.controller';
import { DetectionsService } from './detections/detections.service';
import { KafkaService } from './detections/kafka.service';

@Module({
  controllers: [DetectionsController],
  providers: [DetectionsService, KafkaService],
})
export class AppModule {}
