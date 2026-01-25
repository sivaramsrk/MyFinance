import { Component, OnInit } from '@angular/core';
import { RouterOutlet } from '@angular/router';
import { ApiService } from './api.service';
import { CommonModule } from '@angular/common';

@Component({
  selector: 'app-root',
  imports: [RouterOutlet, CommonModule],
  templateUrl: './app.html',
  styleUrl: './app.css'
})
export class App implements OnInit {
  title = 'Paper Trade';
  backendStatus: string = 'Connecting...';
  backendMessage: string = '';

  constructor(private apiService: ApiService) { }

  ngOnInit() {
    this.apiService.getHealth().subscribe({
      next: (data) => {
        this.backendStatus = data.status;
        this.backendMessage = data.message;
      },
      error: (err) => {
        console.error(err);
        this.backendStatus = 'Offline';
        this.backendMessage = 'Could not connect to backend.';
      }
    });
  }
}
