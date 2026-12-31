/*
 * Beginner note (Anisha):
 * The controller defines my API URLs. It does no heavy work itself;
 * it receives the request and passes it to the service.
 *   GET  /health              -> check backend is running
 *   POST /detections/analyze  -> upload image, get detections
 *   GET  /detections          -> recent detection history
 */

import {
  Controller,
  Get,
  Post,
  UploadedFile,
  UseInterceptors,
} from '@nestjs/common';
import { FileInterceptor } from '@nestjs/platform-express';
import { DetectionsService } from './detections.service';

@Controller()
export class DetectionsController {
  constructor(private readonly detections: DetectionsService) {}

  @Get('health')
  health() {
    return this.detections.health();
  }

  @Post('detections/analyze')
  @UseInterceptors(FileInterceptor('file'))
  analyze(@UploadedFile() file?: Express.Multer.File) {
    return this.detections.analyze(file);
  }

  @Get('detections')
  findAll() {
    return this.detections.findAll();
  }
}
