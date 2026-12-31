/*
 * Beginner note (Anisha):
 * The service contains the real backend logic:
 * 1. check the uploaded file is an image,
 * 2. send it to my Python CV service,
 * 3. save the result in history,
 * 4. publish a Kafka event so other services can react later.
 */

import { BadRequestException, Injectable } from '@nestjs/common';
import axios from 'axios';
import FormData from 'form-data';
import { KafkaService } from './kafka.service';

export interface DetectionRecord {
  id: string;
  fileName: string;
  createdAt: string;
  result: unknown;
}

@Injectable()
export class DetectionsService {
  // Beginner-friendly in-memory history. Swap this array for PostgreSQL
  // or MongoDB later without changing the controller.
  private readonly history: DetectionRecord[] = [];
  private readonly cvServiceUrl =
    process.env.CV_SERVICE_URL ?? 'http://localhost:8000';

  constructor(private readonly kafka: KafkaService) {}

  async analyze(file?: Express.Multer.File) {
    if (!file) throw new BadRequestException('Please upload an image');
    if (!file.mimetype.startsWith('image/')) {
      throw new BadRequestException('Only image files are allowed');
    }

    const form = new FormData();
    form.append('file', file.buffer, {
      filename: file.originalname,
      contentType: file.mimetype,
    });

    const response = await axios.post(`${this.cvServiceUrl}/predict`, form, {
      headers: form.getHeaders(),
      maxBodyLength: Infinity,
    });

    const record: DetectionRecord = {
      id: `${Date.now()}`,
      fileName: file.originalname,
      createdAt: new Date().toISOString(),
      result: response.data,
    };
    this.history.unshift(record);
    await this.kafka.publishDetection({
      id: record.id,
      fileName: record.fileName,
      total: (response.data as { total?: number }).total ?? 0,
      counts: (response.data as { counts?: unknown }).counts ?? {},
      createdAt: record.createdAt,
    });
    return record;
  }

  findAll(): DetectionRecord[] {
    return this.history.slice(0, 20);
  }

  health() {
    return { status: 'ok', service: 'backend', author: 'Anisha', cvServiceUrl: this.cvServiceUrl };
  }
}
