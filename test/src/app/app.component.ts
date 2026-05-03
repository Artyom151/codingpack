
    import { Component, OnInit } from '@angular/core';
    import { HttpClient } from '@angular/common/http';

    interface Item {
    id: number;
    name: string;
    }

    @Component({
    selector: 'app-root',
    templateUrl: './app.component.html',
    styleUrls: ['./app.component.css']
    })
    export class AppComponent implements OnInit {
    message: string = 'Loading...';
    newItem: string = '';
    items: Item[] = [];

    constructor(private http: HttpClient) {}

    ngOnInit(): void {
        this.http.get<any>('/api/hello').subscribe({
            next: (data) => this.message = data.message,
            error: () => this.message = 'Error connecting to server'
        });
    }

    addItem(): void {
        if (this.newItem.trim()) {
            this.items.push({ id: Date.now(), name: this.newItem });
            this.newItem = '';
        }
    }

    removeItem(id: number): void {
        this.items = this.items.filter(item => item.id !== id);
    }
    }
    