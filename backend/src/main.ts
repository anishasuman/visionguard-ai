/*
 * Beginner note (Anisha):
 * This file starts my NestJS backend server.
 * enableCors() allows my React frontend (different port) to call this API.
 */

import { NestFactory } from '@nestjs/core';
import { AppModule } from './app.module';

async function bootstrap() {
  const app = await NestFactory.create(AppModule);
  app.enableCors();
  await app.listen(process.env.PORT ?? 3000);
}
void bootstrap();
