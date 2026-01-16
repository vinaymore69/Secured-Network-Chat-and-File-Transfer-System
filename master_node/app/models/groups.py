"""
Group Chat Management
Handles group creation, membership, and group messaging
"""

from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Table, Text
from sqlalchemy.orm import relationship
from datetime import datetime

from app.models.models import Base


# Association table for group membership
group_members = Table(
    'group_members',
    Base.metadata,
    Column('group_id', Integer, ForeignKey('groups.id'), primary_key=True),
    Column('user_id', Integer, ForeignKey('users.id'), primary_key=True),
    Column('joined_at', DateTime, default=datetime.utcnow)
)


class Group(Base):
    """Group chat model"""
    __tablename__ = 'groups'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100), nullable=False)
    description = Column(Text)
    created_by = Column(Integer, ForeignKey('users.id'), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    is_active = Column(Integer, default=1)
    
    # Relationships
    creator = relationship('User', foreign_keys=[created_by])
    members = relationship('User', secondary=group_members, backref='groups')
    group_messages = relationship('GroupMessage', back_populates='group', cascade='all, delete-orphan')
    
    def __repr__(self):
        return f"<Group(id={self.id}, name='{self.name}', members={len(self.members)})>"


class GroupMessage(Base):
    """Group message model"""
    __tablename__ = 'group_messages'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    group_id = Column(Integer, ForeignKey('groups.id'), nullable=False, index=True)
    sender_id = Column(Integer, ForeignKey('users.id'), nullable=False, index=True)
    content = Column(Text, nullable=False)  # Encrypted content
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    
    # Relationships
    group = relationship('Group', back_populates='group_messages')
    sender = relationship('User')
    
    def __repr__(self):
        return f"<GroupMessage(id={self.id}, group_id={self.group_id}, sender_id={self.sender_id})>"
